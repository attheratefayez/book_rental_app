from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import select

from auth_service.models import User
from auth_service.service import suspend_user, unsuspend_user
from book_service.models import Book
from rental_service.models import Rental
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
