from fastapi import APIRouter, Depends, HTTPException, status

from auth_service.models import User
from auth_service.service import hash_password
from shared.auth import require_role
from shared.database import create_async_session_factory, create_engine
from shared.config import settings
from sqlalchemy import select

router = APIRouter(prefix="/staff", tags=["staff"])

engine = create_engine(str(settings.auth_db_path))
async_session_factory = create_async_session_factory(engine)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_staff(
    email: str,
    password: str,
    full_name: str,
    manager: dict = Depends(require_role("manager")),
):
    async with async_session_factory() as session:
        result = await session.execute(select(User).where(User.email == email))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Email already registered")

        staff = User(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            role="staff",
            managed_by=manager["id"],
        )
        session.add(staff)
        await session.commit()
        await session.refresh(staff)

    return {
        "id": staff.id,
        "email": staff.email,
        "full_name": staff.full_name,
        "role": staff.role,
        "is_verified": staff.is_verified,
        "created_at": staff.created_at.isoformat() if staff.created_at else None,
    }


@router.get("")
async def list_staff(manager: dict = Depends(require_role("manager"))):
    async with async_session_factory() as session:
        result = await session.execute(
            select(User).where(User.role == "staff").order_by(User.created_at.desc())
        )
        staff_list = result.scalars().all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role,
            "is_verified": u.is_verified,
            "created_at": u.created_at.isoformat() if u.created_at else None,
        }
        for u in staff_list
    ]


@router.delete("/{staff_id}")
async def deactivate_staff(
    staff_id: str,
    manager: dict = Depends(require_role("manager")),
):
    async with async_session_factory() as session:
        result = await session.execute(
            select(User).where(User.id == staff_id, User.role == "staff")
        )
        staff = result.scalar_one_or_none()
        if not staff:
            raise HTTPException(status_code=404, detail="Staff not found")

        staff.is_verified = False
        await session.commit()

    return {"message": "Staff deactivated"}
