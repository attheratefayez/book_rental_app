from pydantic import BaseModel

from fastapi import APIRouter, Depends, HTTPException, status

from auth_service.models import User
from auth_service.service import hash_password, verify_password
from shared.auth import require_role
from shared.database import create_async_session_factory, create_engine
from shared.config import settings
from sqlalchemy import select

router = APIRouter(prefix="/staff", tags=["staff"])

engine = create_engine(str(settings.auth_db_path))
async_session_factory = create_async_session_factory(engine)


class UpdateStaffRequest(BaseModel):
    email: str | None = None
    full_name: str | None = None
    password: str | None = None
    is_verified: bool | None = None


class CreateStaffRequest(BaseModel):
    email: str
    password: str
    full_name: str
    manager_password: str


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_staff(
    body: CreateStaffRequest,
    manager: dict = Depends(require_role("manager")),
):
    async with async_session_factory() as session:
        # Verify manager's password
        mgr = await session.get(User, manager["id"])
        if not mgr or not verify_password(body.manager_password, mgr.password_hash):
            raise HTTPException(status_code=403, detail="Manager password is incorrect")

        # Check email uniqueness
        result = await session.execute(select(User).where(User.email == body.email))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Email already registered")

        staff = User(
            email=body.email,
            password_hash=hash_password(body.password),
            full_name=body.full_name,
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
        "is_suspended": staff.is_suspended,
        "created_at": staff.created_at.isoformat() if staff.created_at else None,
    }


@router.get("")
async def list_staff(manager: dict = Depends(require_role("manager"))):
    async with async_session_factory() as session:
        result = await session.execute(
            select(User).where(User.role == "staff", User.is_deleted == False).order_by(User.created_at.desc())
        )
        staff_list = result.scalars().all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role,
            "is_verified": u.is_verified,
            "is_suspended": u.is_suspended,
            "created_at": u.created_at.isoformat() if u.created_at else None,
        }
        for u in staff_list
    ]


@router.put("/{staff_id}")
async def update_staff(
    staff_id: str,
    body: UpdateStaffRequest,
    manager: dict = Depends(require_role("manager")),
):
    async with async_session_factory() as session:
        result = await session.execute(
            select(User).where(User.id == staff_id, User.role == "staff")
        )
        staff = result.scalar_one_or_none()
        if not staff:
            raise HTTPException(status_code=404, detail="Staff not found")

        if body.email is not None and body.email != staff.email:
            dup = await session.execute(select(User).where(User.email == body.email))
            if dup.scalar_one_or_none():
                raise HTTPException(status_code=400, detail="Email already in use")
            staff.email = body.email

        if body.full_name is not None:
            staff.full_name = body.full_name
        if body.is_verified is not None:
            staff.is_verified = body.is_verified
        if body.password:
            staff.password_hash = hash_password(body.password)

        await session.commit()
        await session.refresh(staff)

    return {
        "id": staff.id,
        "email": staff.email,
        "full_name": staff.full_name,
        "role": staff.role,
        "is_verified": staff.is_verified,
        "is_suspended": staff.is_suspended,
        "created_at": staff.created_at.isoformat() if staff.created_at else None,
    }


@router.delete("/{staff_id}")
async def delete_staff(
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

        staff.is_deleted = True
        await session.commit()

    return {"message": "Staff deleted"}
