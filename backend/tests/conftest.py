import os

os.environ["AUTH_DB_PATH"] = "/tmp/test_auth.db"
os.environ["BOOKS_DB_PATH"] = "/tmp/test_books.db"
os.environ["RENTALS_DB_PATH"] = "/tmp/test_rentals.db"
os.environ["JWT_SECRET_KEY"] = "test-secret-key"

import uuid
from datetime import datetime, timezone, timedelta

import pytest
from httpx import ASGITransport, AsyncClient
from jose import jwt

# Import service modules to trigger engine creation with test paths
from auth_service import service as auth_service_module
from book_service import service as book_service_module
from rental_service import service as rental_service_module
from shared.config import settings
from shared.database import BookRentalModelBase


async def create_tables():
    for engine in [
        auth_service_module.engine,
        book_service_module.engine,
        rental_service_module.engine,
    ]:
        async with engine.begin() as conn:
            await conn.exec_driver_sql("PRAGMA journal_mode=WAL")
            await conn.exec_driver_sql("PRAGMA foreign_keys=ON")
            await conn.run_sync(BookRentalModelBase.metadata.create_all)


ENGINE_TABLES = {
    auth_service_module.engine: ["users", "verification_tokens"],
    book_service_module.engine: ["books", "categories", "book_categories"],
    rental_service_module.engine: ["rentals"],
}


@pytest.fixture(autouse=True)
async def setup_db():
    await create_tables()
    yield
    for engine, tables in ENGINE_TABLES.items():
        async with engine.begin() as conn:
            for table in reversed(tables):
                await conn.exec_driver_sql(f"DELETE FROM {table}")


@pytest.fixture
async def auth_client():
    from auth_service.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
async def book_client():
    from book_service.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
async def staff_token():
    user_id = str(uuid.uuid4())
    email = f"staff-{user_id[:8]}@test.com"
    async with auth_service_module.async_session_factory() as session:
        from auth_service.models import User

        session.add(User(
            id=user_id,
            email=email,
            password_hash="dummy",
            full_name="Staff User",
            role="staff",
            is_verified=True,
        ))
        await session.commit()

    token = jwt.encode(
        {
            "sub": user_id,
            "role": "staff",
            "is_verified": True,
            "exp": datetime.now(timezone.utc) + timedelta(hours=1),
            "type": "access",
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    return token


@pytest.fixture
async def user_token():
    user_id = str(uuid.uuid4())
    email = f"user-{user_id[:8]}@test.com"
    async with auth_service_module.async_session_factory() as session:
        from auth_service.models import User

        session.add(User(
            id=user_id,
            email=email,
            password_hash="dummy",
            full_name="Normal User",
            role="user",
            is_verified=True,
        ))
        await session.commit()

    token = jwt.encode(
        {
            "sub": user_id,
            "role": "user",
            "is_verified": True,
            "exp": datetime.now(timezone.utc) + timedelta(hours=1),
            "type": "access",
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    return token


@pytest.fixture
async def manager_token():
    user_id = str(uuid.uuid4())
    email = f"manager-{user_id[:8]}@test.com"
    async with auth_service_module.async_session_factory() as session:
        from auth_service.models import User
        from auth_service.service import hash_password

        session.add(User(
            id=user_id,
            email=email,
            password_hash=hash_password("ManagerPass123"),
            full_name="Manager User",
            role="manager",
            is_verified=True,
        ))
        await session.commit()

    token = jwt.encode(
        {
            "sub": user_id,
            "role": "manager",
            "is_verified": True,
            "exp": datetime.now(timezone.utc) + timedelta(hours=1),
            "type": "access",
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    return token, user_id


@pytest.fixture
async def main_client():
    from main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
