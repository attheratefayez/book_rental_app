from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import func, select

from auth_service.models import User
from auth_service.service import suspend_user, unsuspend_user
from book_service.models import Book
from rental_service.models import FinePayment, Rental
from shared.config import settings
from shared.database import create_async_session_factory, create_engine

engine = create_engine(str(settings.rentals_db_path))
async_session_factory = create_async_session_factory(engine)

books_engine = create_engine(str(settings.books_db_path))
books_session_factory = create_async_session_factory(books_engine)

auth_engine = create_engine(str(settings.auth_db_path))
auth_session_factory = create_async_session_factory(auth_engine)

utcnow = datetime.utcnow


async def get_book_title(book_id: str) -> str | None:
    async with books_session_factory() as session:
        result = await session.execute(select(Book.title).where(Book.id == book_id))
        row = result.one_or_none()
        return row[0] if row else None


async def get_user_name(user_id: str) -> str | None:
    async with auth_session_factory() as session:
        result = await session.execute(select(User.full_name).where(User.id == user_id))
        row = result.one_or_none()
        return row[0] if row else None


async def get_active_overdue_count(user_id: str) -> int:
    async with async_session_factory() as session:
        result = await session.execute(
            select(Rental).where(
                Rental.user_id == user_id,
                Rental.status == "active",
                Rental.due_at < utcnow(),
            )
        )
        return len(result.scalars().all())


async def get_active_rental_count(user_id: str) -> int:
    async with async_session_factory() as session:
        result = await session.execute(
            select(func.count(Rental.id)).where(
                Rental.user_id == user_id,
                Rental.status == "active",
            )
        )
        return result.scalar() or 0


async def get_unpaid_fines_total(user_id: str) -> float:
    async with async_session_factory() as session:
        result = await session.execute(
            select(func.coalesce(func.sum(Rental.fine), 0)).where(
                Rental.user_id == user_id,
                Rental.status == "returned",
                Rental.fine > 0,
                Rental.fine_paid == False,
            )
        )
        return round(result.scalar() or 0, 2)


async def check_rental_eligibility(user_id: str) -> tuple[bool, str]:
    active = await get_active_rental_count(user_id)
    if active >= 3:
        return False, f"You already have {active} active rentals (max 3)."

    overdue = await get_active_overdue_count(user_id)
    if overdue > 0:
        return False, "You have overdue books. Return them before renting again."

    unpaid = await get_unpaid_fines_total(user_id)
    if unpaid > 0:
        return False, f"You have ${unpaid:.2f} in unpaid fines. Pay them before renting again."

    return True, ""


async def calculate_and_update_fines(user_id: str) -> dict[str, float]:
    async with async_session_factory() as session:
        result = await session.execute(
            select(Rental).where(
                Rental.user_id == user_id,
                Rental.status == "active",
                Rental.due_at < utcnow(),
            )
        )
        overdue = list(result.scalars().all())
        totals = {}
        now = utcnow()
        for rental in overdue:
            days_overdue = max(0, (now - rental.due_at.replace(tzinfo=None)).days)
            fine = round(days_overdue * settings.overdue_fine_per_day, 2)
            if fine != rental.fine:
                rental.fine = fine
        await session.commit()
        for rental in overdue:
            totals[rental.id] = rental.fine
        return totals


async def check_and_update_suspension(user_id: str) -> bool:
    count = await get_active_overdue_count(user_id)
    async with auth_session_factory() as session:
        user = await session.get(User, user_id)
        if not user:
            return False
        if count >= settings.suspension_overdue_threshold:
            if not user.is_suspended:
                await suspend_user(user_id)
            return True
        else:
            if user.is_suspended:
                await unsuspend_user(user_id)
            return False


async def rent_book(user_id: str, book_id: str, days: int) -> Rental:
    can_rent, reason = await check_rental_eligibility(user_id)
    if not can_rent:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=reason)

    async with auth_session_factory() as session:
        user = await session.get(User, user_id)
        if user and user.is_suspended:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account suspended due to overdue books. Please return overdue books to resume renting.",
            )

    await check_and_update_suspension(user_id)

    async with auth_session_factory() as session:
        user = await session.get(User, user_id)
        if user and user.is_suspended:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account suspended due to overdue books. Please return overdue books to resume renting.",
            )

    async with books_session_factory() as bsession:
        book = await bsession.get(Book, book_id)
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        if book.available_copies < 1:
            raise HTTPException(status_code=400, detail="No copies available")
        book.available_copies -= 1
        await bsession.commit()

    try:
        async with async_session_factory() as session:
            rental = Rental(
                user_id=user_id,
                book_id=book_id,
                due_at=utcnow() + timedelta(days=days),
            )
            session.add(rental)
            await session.commit()
            await session.refresh(rental)
            return rental
    except Exception:
        async with books_session_factory() as bsession:
            book = await bsession.get(Book, book_id)
            if book:
                book.available_copies += 1
                await bsession.commit()
        raise


async def return_book(rental_id: str, processed_by: str) -> Rental | None:
    async with async_session_factory() as session:
        result = await session.execute(
            select(Rental).where(Rental.id == rental_id, Rental.status == "active")
        )
        rental = result.scalar_one_or_none()
        if not rental:
            return None

        now = utcnow()
        rental.status = "returned"
        rental.returned_at = now
        rental.processed_by = processed_by

        if rental.due_at < now:
            days_overdue = max(0, (now - rental.due_at).days)
            rental.fine = round(days_overdue * settings.overdue_fine_per_day, 2)

        await session.commit()
        await session.refresh(rental)

    async with books_session_factory() as bsession:
        book = await bsession.get(Book, rental.book_id)
        if book:
            book.available_copies += 1
            await bsession.commit()

    await check_and_update_suspension(rental.user_id)

    return rental


async def pay_fine(rental_id: str, paid_by: str, notes: str = "") -> FinePayment:
    async with async_session_factory() as session:
        rental = await session.get(Rental, rental_id)
        if not rental:
            raise HTTPException(status_code=404, detail="Rental not found")
        if rental.fine <= 0:
            raise HTTPException(status_code=400, detail="No fine to pay")
        if rental.fine_paid:
            raise HTTPException(status_code=400, detail="Fine already paid")

        payment = FinePayment(
            rental_id=rental_id,
            amount=rental.fine,
            paid_by=paid_by,
            notes=notes,
        )
        session.add(payment)

        rental.fine_paid = True
        rental.fine_paid_by = paid_by
        rental.fine_paid_at = utcnow()

        await session.commit()
        await session.refresh(payment)
        return payment


async def get_unpaid_fines() -> list[Rental]:
    async with async_session_factory() as session:
        result = await session.execute(
            select(Rental).where(
                Rental.fine > 0,
                Rental.fine_paid == False,
            ).order_by(Rental.returned_at.desc())
        )
        return list(result.scalars().all())


async def get_user_rentals(user_id: str) -> list[Rental]:
    async with async_session_factory() as session:
        result = await session.execute(
            select(Rental)
            .where(Rental.user_id == user_id)
            .order_by(Rental.rented_at.desc())
        )
        return list(result.scalars().all())


async def get_all_rentals(
    status: str | None = None, user_id: str | None = None
) -> list[Rental]:
    async with async_session_factory() as session:
        query = select(Rental).order_by(Rental.rented_at.desc())
        if status:
            query = query.where(Rental.status == status)
        if user_id:
            query = query.where(Rental.user_id == user_id)
        result = await session.execute(query)
        return list(result.scalars().all())


async def get_overdue_rentals() -> list[Rental]:
    async with async_session_factory() as session:
        result = await session.execute(
            select(Rental).where(
                Rental.status == "active", Rental.due_at < utcnow()
            )
        )
        return list(result.scalars().all())


async def get_fines(
    paid: bool | None = None,
    user_id: str | None = None,
) -> list[Rental]:
    async with async_session_factory() as session:
        query = select(Rental).where(Rental.fine > 0).order_by(Rental.returned_at.desc().nullslast(), Rental.due_at.desc())
        if paid is not None:
            query = query.where(Rental.fine_paid == paid)
        if user_id:
            query = query.where(Rental.user_id == user_id)
        result = await session.execute(query)
        return list(result.scalars().all())
