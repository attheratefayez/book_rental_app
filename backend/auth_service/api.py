from pathlib import Path
from fastapi import APIRouter, Depends, File, UploadFile, status
from fastapi.exceptions import HTTPException
from PIL import Image

from auth_service.models import User, VerificationToken
from auth_service.schemas import (
    EmailVerificationRequest,
    LoginRequest,
    RegisterRequest,
    TokenRefreshRequest,
    TokenResponse,
    UpdateProfileRequest,
    UserResponse,
)
from auth_service.service import (
    authenticate_user,
    get_user_by_id,
    refresh_access_token,
    register,
    update_profile,
    verify_email,
)
from shared.auth import get_current_user
from shared.config import settings
from shared.database import BookRentalModelBase, create_engine

AVATAR_DIR = Path(__file__).resolve().parent.parent / "uploads" / "avatars"

auth_router = APIRouter(prefix="/auth", tags=["auth"])


def user_to_response(u: User) -> UserResponse:
    return UserResponse(
        id=u.id,
        email=u.email,
        full_name=u.full_name,
        role=u.role,
        created_at=u.created_at.isoformat() if u.created_at else "",
        is_verified=u.is_verified,
        is_suspended=u.is_suspended,
        suspended_at=u.suspended_at.isoformat() if u.suspended_at else None,
        avatar_url=u.avatar_url,
        managed_by=u.managed_by,
    )


async def init_db():
    engine = create_engine(str(settings.auth_db_path))
    async with engine.begin() as conn:
        await conn.exec_driver_sql("PRAGMA journal_mode=WAL")
        await conn.exec_driver_sql("PRAGMA foreign_keys=ON")
        await conn.run_sync(lambda sync_conn: BookRentalModelBase.metadata.create_all(
            sync_conn, tables=[User.__table__, VerificationToken.__table__], checkfirst=True
        ))
    await engine.dispose()


@auth_router.post("/signup", response_model=UserResponse)
async def signup_endpoint(body: RegisterRequest):
    try:
        new_user = await register(**body.model_dump())
        return user_to_response(new_user)

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@auth_router.post("/verify_email")
async def verify_email_endpoint(body: EmailVerificationRequest):
    try:
        await verify_email(body.token)
        return "Email is Verified. You may login."

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@auth_router.post("/login", response_model=TokenResponse)
async def login_endpoint(body: LoginRequest):
    try:
        access_token, refresh_token, _ = await authenticate_user(
            body.email, body.password
        )
        return TokenResponse(access_token=access_token, refresh_token=refresh_token)

    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@auth_router.post("/refresh", response_model=TokenResponse)
async def refresh_endpoint(body: TokenRefreshRequest):
    try:
        new_access = await refresh_access_token(body.refresh_token)
        return TokenResponse(access_token=new_access, refresh_token=body.refresh_token)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        )


@auth_router.get("/me", response_model=UserResponse)
async def me_endpoint(user: dict = Depends(get_current_user)):
    db_user = await get_user_by_id(user["id"])
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user_to_response(db_user)


@auth_router.put("/me", response_model=UserResponse)
async def update_me_endpoint(body: UpdateProfileRequest, user: dict = Depends(get_current_user)):
    try:
        updated = await update_profile(user["id"], body.model_dump(exclude_none=True))
        return user_to_response(updated)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@auth_router.post("/me/avatar", response_model=UserResponse)
async def upload_avatar_endpoint(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="File must be an image"
        )

    AVATAR_DIR.mkdir(parents=True, exist_ok=True)
    ext = "jpg"
    filename = f"{user['id']}.{ext}"
    filepath = AVATAR_DIR / filename

    try:
        image = Image.open(file.file)
        image = image.convert("RGB")
        size = min(image.width, image.height)
        left = (image.width - size) // 2
        top = (image.height - size) // 2
        image = image.crop((left, top, left + size, top + size))
        image = image.resize((400, 400), Image.LANCZOS)
        image.save(filepath, "JPEG", quality=90)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to process image. The file may be corrupted or invalid.",
        )

    avatar_url = f"/uploads/avatars/{filename}"
    try:
        updated = await update_profile(user["id"], {"avatar_url": avatar_url})
        return user_to_response(updated)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
