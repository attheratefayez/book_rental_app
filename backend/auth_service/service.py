import uuid
from datetime import datetime, timedelta, timezone
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy import select

from auth_service.models import User, VerificationToken
from shared.config import settings
from shared.database import create_engine, create_async_session_factory

pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")
engine = create_engine(str(settings.auth_db_path))
async_session_factory = create_async_session_factory(engine)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_pwd: str, hashed_pwd: str) -> bool:
    return pwd_context.verify(plain_pwd, hashed_pwd)


def create_access_token(
    user_id: str,
    role: str,
    email: str,
    full_name: str,
    is_verified: bool = False,
) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.jwt_access_expire_minutes
    )
    payload = {
        "sub": user_id,
        "email": email,
        "full_name": full_name,
        "role": role,
        "is_verified": is_verified,
        "exp": expire,
        "type": "access",
    }

    return jwt.encode(
        payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )


def create_refresh_token(user_id: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.jwt_refresh_expire_days
    )
    payload = {"sub": user_id, "exp": expire, "type": "refresh"}

    return jwt.encode(
        payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )


async def refresh_access_token(refresh_token: str):
    try:
        payload = jwt.decode(
            refresh_token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        if payload.get("type") != "refresh":
            raise ValueError("Invalid token type")
        user_id = payload.get("sub")

        async with async_session_factory() as session:
            result = await session.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            if not user:
                raise ValueError("User not found")

            new_access = create_access_token(user.id, user.role, user.email, user.full_name, user.is_verified)
            return new_access
    except Exception:
        raise ValueError("Invalid or expired refresh token")


async def register(email: str, password: str, full_name: str):

    async with async_session_factory() as session:
        result = await session.execute(select(User).where(User.email == email))

        if result.scalar_one_or_none():
            raise ValueError("Email already registered.")

        password_hash = hash_password(password)

        user_dict = {
            "email": email,
            "password_hash": password_hash,
            "full_name": full_name,
        }
        new_user = User(**user_dict)

        session.add(new_user)
        await session.flush()
        await session.refresh(new_user)

        verification_token_dict = {
            "user_id": new_user.id,
            "token": str(uuid.uuid4()),
            "expires_at": datetime.now(timezone.utc) + timedelta(hours=24),
        }

        verification_token = VerificationToken(**verification_token_dict)
        session.add(verification_token)
        await session.commit()

        return new_user


async def authenticate_user(email: str, password: str):

    async with async_session_factory() as session:
        result = await session.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user or not verify_password(password, user.password_hash):
            raise ValueError("Incorrect email or password.")

        if user.is_deleted:
            raise ValueError("This account has been deleted.")

        if not user.is_verified:
            raise ValueError("Email not yet verified.")

        access_token = create_access_token(user.id, user.role, user.email, user.full_name, user.is_verified)
        refresh_token = create_refresh_token(user.id)

        return (access_token, refresh_token, user)


async def get_user_by_id(user_id: str) -> User | None:
    async with async_session_factory() as session:
        result = await session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()


async def update_profile(user_id: str, data: dict) -> User:
    data = dict(data)
    async with async_session_factory() as session:
        user = await session.get(User, user_id)
        if not user:
            raise ValueError("User not found")

        current_password = data.pop("current_password", None)
        if current_password and not verify_password(current_password, user.password_hash):
            raise ValueError("Current password is incorrect")

        if "email" in data and data["email"] and data["email"] != user.email:
            result = await session.execute(select(User).where(User.email == data["email"]))
            if result.scalar_one_or_none():
                raise ValueError("Email already in use")

        updatable = {"full_name", "email", "avatar_url"}
        for key in updatable:
            if key in data and data[key] is not None:
                setattr(user, key, data[key])

        if data.get("password"):
            user.password_hash = hash_password(data["password"])

        await session.commit()
        await session.refresh(user)
        return user


async def verify_email(token: str):

    async with async_session_factory() as session:
        result = await session.execute(select(VerificationToken).where(
            VerificationToken.token == token,
            VerificationToken.used_at.is_(None),
            VerificationToken.expires_at > datetime.now(timezone.utc)
        ))

        verified_token = result.scalar_one_or_none()
        if not verified_token:
            # TODO: maybe remove the user if the token is expired
            raise ValueError("Invalid or Expired Token.")

        verified_token.used_at = datetime.now(timezone.utc)

        user = await session.get(User, verified_token.user_id)
        user.is_verified = True

        await session.commit()
        return user


async def suspend_user(user_id: str, reason: str = "") -> User | None:
    async with async_session_factory() as session:
        user = await session.get(User, user_id)
        if not user:
            return None
        user.is_suspended = True
        user.suspended_at = datetime.now(timezone.utc)
        await session.commit()
        await session.refresh(user)
        return user


async def unsuspend_user(user_id: str) -> User | None:
    async with async_session_factory() as session:
        user = await session.get(User, user_id)
        if not user:
            return None
        user.is_suspended = False
        user.suspended_at = None
        await session.commit()
        await session.refresh(user)
        return user




