from pydantic import BaseModel

from fastapi import APIRouter, Depends, HTTPException, status

from auth_service.models import User
from auth_service.service import hash_password, suspend_user, unsuspend_user
from shared.auth import ROLE_HIERARCHY, require_role
from shared.database import create_async_session_factory, create_engine
from shared.config import settings
from sqlalchemy import select

router = APIRouter(prefix="/users", tags=["users"])

engine = create_engine(str(settings.auth_db_path))
async_session_factory = create_async_session_factory(engine)


class UpdateUserRequest(BaseModel):
    email: str | None = None
    full_name: str | None = None
    password: str | None = None
    is_verified: bool | None = None


class UpdateRoleRequest(BaseModel):
    role: str


@router.get("")
async def list_users(manager: dict = Depends(require_role("manager"))):
    async with async_session_factory() as session:
        result = await session.execute(
            select(User).where(User.role == "user").order_by(User.created_at.desc())
        )
        users = result.scalars().all()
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
        for u in users
    ]


@router.put("/{user_id}")
async def update_user(
    user_id: str,
    body: UpdateUserRequest,
    manager: dict = Depends(require_role("manager")),
):
    async with async_session_factory() as session:
        result = await session.execute(
            select(User).where(User.id == user_id, User.role == "user")
        )
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if body.email is not None and body.email != user.email:
            dup = await session.execute(select(User).where(User.email == body.email))
            if dup.scalar_one_or_none():
                raise HTTPException(status_code=400, detail="Email already in use")
            user.email = body.email

        if body.full_name is not None:
            user.full_name = body.full_name
        if body.is_verified is not None:
            user.is_verified = body.is_verified
        if body.password:
            user.password_hash = hash_password(body.password)

        await session.commit()
        await session.refresh(user)

    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "is_verified": user.is_verified,
        "is_suspended": user.is_suspended,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


@router.post("/{user_id}/suspend")
async def suspend_user_endpoint(
    user_id: str,
    manager: dict = Depends(require_role("manager")),
):
    user = await suspend_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": user.id,
        "is_suspended": user.is_suspended,
        "suspended_at": user.suspended_at.isoformat() if user.suspended_at else None,
    }


@router.post("/{user_id}/unsuspend")
async def unsuspend_user_endpoint(
    user_id: str,
    manager: dict = Depends(require_role("manager")),
):
    user = await unsuspend_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": user.id,
        "is_suspended": user.is_suspended,
        "suspended_at": None,
    }


@router.put("/{user_id}/role")
async def update_user_role_endpoint(
    user_id: str,
    body: UpdateRoleRequest,
    admin: dict = Depends(require_role("admin")),
):
    if body.role not in ROLE_HIERARCHY:
        raise HTTPException(status_code=400, detail=f"Invalid role: {body.role}")
    async with async_session_factory() as session:
        user = await session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        user.role = body.role
        if body.role in ("staff", "manager"):
            user.managed_by = admin["id"]
            user.is_verified = True
        await session.commit()
        await session.refresh(user)
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "is_verified": user.is_verified,
        "is_suspended": user.is_suspended,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }
