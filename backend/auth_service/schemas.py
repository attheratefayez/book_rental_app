from pydantic import BaseModel, EmailStr


class RegisterRequest(BaseModel):
    """
    Data required for registering a new user.
    """
    email: EmailStr
    password: str
    full_name: str

class EmailVerificationRequest(BaseModel):
    """
    Data required for verifying a email..
    """
    token: str

class LoginRequest(BaseModel):
    """
    Data required for user login.
    """
    email: EmailStr
    password: str


class TokenRefreshRequest(BaseModel):
    """
    Data required to refresh an access token.
    """
    refresh_token: str


class TokenResponse(BaseModel):
    """
    JWT tokens returned after successful login.
    """
    access_token: str
    refresh_token: str


class UpdateProfileRequest(BaseModel):
    current_password: str | None = None
    full_name: str | None = None
    email: EmailStr | None = None
    password: str | None = None
    avatar_url: str | None = None


class UserResponse(BaseModel):
    """
    Public user data returned after registration or profile requests.
    """
    id: str
    email: EmailStr
    full_name: str
    role: str
    created_at: str
    is_verified: bool
    is_suspended: bool = False
    suspended_at: str | None = None
    avatar_url: str | None = None
    managed_by: str | None = None
