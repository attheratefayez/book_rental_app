import asyncio
from sqlalchemy import select
from shared.database import BookRentalModelBase
from auth_service.models import User
from auth_service.service import hash_password
from auth_service import service as auth_service_module

USERS = [
    # (email, password, full_name, role)
    ("admin@bookrental.com", "admin123", "Admin User", "admin"),
    ("manager1@bookrental.com", "admin123", "Alice Manager", "manager"),
    ("manager2@bookrental.com", "admin123", "Bob Manager", "manager"),
    ("staff1@bookrental.com", "staff123", "Carol Staff", "staff"),
    ("staff2@bookrental.com", "staff123", "Dave Staff", "staff"),
    ("staff3@bookrental.com", "staff123", "Eve Staff", "staff"),
]

async def seed():
    engine = auth_service_module.engine
    async_session_factory = auth_service_module.async_session_factory
    async with engine.begin() as conn:
        await conn.run_sync(BookRentalModelBase.metadata.create_all)
    
    async with async_session_factory() as session:
        count = 0
        for email, password, full_name, role in USERS:
            dup = await session.execute(select(User).where(User.email == email))
            if dup.scalar_one_or_none():
                print(f"  Skipping existing: {email}")
                continue
            user = User(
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
        print(f"Seeded {count} users (1 admin, 2 managers, 3 staff).")

asyncio.run(seed())
