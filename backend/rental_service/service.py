from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import select

from book_service.models import Book
from rental_service.models import Rental
from shared.config import settings
from shared.database import create_async_session_factory, create_engine

engine = create_engine(str(settings.rentals_db_path))
async_session_factory = create_async_session_factory(engine)

books_engine = create_engine(str(settings.books_db_path))
books_session_factory = create_async_session_factory(books_engine)


async def get_book_title(book_id: str) -> str | None:
    async with books_session_factory() as session:
        result = await session.execute(select(Book.title).where(Book.id == book_id))
        row = result.one_or_none()
        return row[0] if row else None


async def rent_book(user_id: str, book_id: str, days: int) -> Rental:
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
                due_at=datetime.now(timezone.utc) + timedelta(days=days),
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
        rental.status = "returned"
        rental.returned_at = datetime.now(timezone.utc)
        rental.processed_by = processed_by
        await session.commit()
        await session.refresh(rental)

    async with books_session_factory() as bsession:
        book = await bsession.get(Book, rental.book_id)
        if book:
            book.available_copies += 1
            await bsession.commit()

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
                Rental.status == "active", Rental.due_at < datetime.now(timezone.utc)
            )
        )
        return list(result.scalars().all())
