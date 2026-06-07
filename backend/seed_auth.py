import asyncio
import uuid
from sqlalchemy import select
from shared.database import BookRentalModelBase
from auth_service.models import User
from auth_service.service import hash_password
from auth_service import service as auth_service_module

USERS = [
    # (id, email, password, full_name, role)
    ("m1", "manager1@example.com", "admin123", "Alice Manager", "manager"),
    ("m2", "manager2@example.com", "admin123", "Bob Manager", "manager"),
    ("s1", "staff1@example.com", "staff123", "Carol Staff", "staff"),
    ("s2", "staff2@example.com", "staff123", "Dave Staff", "staff"),
    ("s3", "staff3@example.com", "staff123", "Eve Staff", "staff"),
]

async def seed():
    engine = auth_service_module.engine
    async_session_factory = auth_service_module.async_session_factory
    async with engine.begin() as conn:
        await conn.run_sync(BookRentalModelBase.metadata.create_all)
    
    async with async_session_factory() as session:
        count = 0
        for uid, email, password, full_name, role in USERS:
            dup = await session.execute(select(User).where(User.email == email))
            if dup.scalar_one_or_none():
                print(f"  Skipping existing: {email}")
                continue
            user = User(
                id=uid,
                email=email,
                password_hash=hash_password(password),
                full_name=full_name,
                role=role,
                is_verified=True,
                is_deleted=False,
            )
            session.add(user)
            count += 1
        await session.commit()
        print(f"Seeded {count} users (2 managers, 3 staff).")

asyncio.run(seed())
