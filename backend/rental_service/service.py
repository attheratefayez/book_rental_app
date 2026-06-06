from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from rental_service.models import Rental
from shared.config import settings
from shared.database import create_async_session_factory, create_engine

engine = create_engine(str(settings.rentals_db_path))
async_session_factory = create_async_session_factory(engine)


async def rent_book(user_id: str, book_id: str, days: int) -> Rental:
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
