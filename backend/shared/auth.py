from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from shared.config import settings

security = HTTPBearer()

ROLE_HIERARCHY = {"user": 0, "staff": 1, "manager": 2, "admin": 3}


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        return {
            "id": payload.get("sub"),
            "role": payload.get("role"),
            "is_verified": payload.get("is_verified", False),
        }
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )


def require_role(min_role: str):
    async def role_checker(user: dict = Depends(get_current_user)):
        if ROLE_HIERARCHY.get(user.get("role", ""), -1) < ROLE_HIERARCHY.get(
            min_role, 0
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return user

    return role_checker
