from fastapi import APIRouter, Depends, status
from fastapi.exceptions import HTTPException

from auth_service.schemas import (
    EmailVerificationRequest,
    LoginRequest,
    RegisterRequest,
    TokenRefreshRequest,
    TokenResponse,
    UserResponse,
)
from auth_service.service import (
    authenticate_user,
    get_user_by_id,
    refresh_access_token,
    register,
    verify_email,
)
from shared.auth import get_current_user

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post("/signup", response_model=UserResponse)
async def signup_endpoint(body: RegisterRequest):
    try:
        new_user = await register(**body.model_dump())

        return UserResponse(
            id=new_user.id,
            email=new_user.email,
            full_name=new_user.full_name,
            role=new_user.role,
            created_at=new_user.created_at.isoformat(),
            is_verified=new_user.is_verified,
        )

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
    return UserResponse(
        id=db_user.id,
        email=db_user.email,
        full_name=db_user.full_name,
        role=db_user.role,
        created_at=db_user.created_at.isoformat() if db_user.created_at else "",
        is_verified=db_user.is_verified,
    )
