from fastapi import APIRouter, status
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
    refresh_access_token,
    register,
    verify_email,
)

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
