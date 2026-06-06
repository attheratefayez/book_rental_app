from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase


class BookRentalModelBase(DeclarativeBase):
    pass


def create_engine(db_path: str) -> AsyncEngine:
    """
    Creates an database connection with given database path.
    """

    sqlite_url = f"sqlite+aiosqlite:///{db_path}"
    engine = create_async_engine(sqlite_url, echo=False)

    return engine


def create_async_session_factory(engine: AsyncEngine):
    """
    Creates a database session.
    """
    return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
