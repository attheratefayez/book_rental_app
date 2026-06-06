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
