import uuid
from datetime import datetime, timedelta, timezone

import pytest
from jose import jwt
from shared.config import settings


@pytest.mark.asyncio
async def test_get_current_user_valid_token(auth_client):
    from shared.auth import get_current_user
    from fastapi import HTTPException

    user_id = str(uuid.uuid4())
    token = jwt.encode(
        {
            "sub": user_id,
            "role": "user",
            "is_verified": True,
            "exp": datetime.now(timezone.utc) + timedelta(hours=1),
            "type": "access",
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    class MockCredentials:
        credentials = token

    result = await get_current_user(MockCredentials())
    assert result["id"] == user_id
    assert result["role"] == "user"
    assert result["is_verified"] is True


@pytest.mark.asyncio
async def test_get_current_user_expired_token(auth_client):
    from shared.auth import get_current_user
    from fastapi import HTTPException

    token = jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "role": "user",
            "exp": datetime.now(timezone.utc) - timedelta(hours=1),
            "type": "access",
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    class MockCredentials:
        credentials = token

    with pytest.raises(HTTPException) as exc:
        await get_current_user(MockCredentials())
    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_bad_token(auth_client):
    from shared.auth import get_current_user
    from fastapi import HTTPException

    class MockCredentials:
        credentials = "definitely-not-a-valid-jwt"

    with pytest.raises(HTTPException) as exc:
        await get_current_user(MockCredentials())
    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_require_role_allows():
    from shared.auth import require_role

    checker = require_role("staff")
    result = await checker({"role": "manager", "id": "123"})
    assert result["role"] == "manager"


@pytest.mark.asyncio
async def test_require_role_denies():
    from shared.auth import require_role
    from fastapi import HTTPException

    checker = require_role("staff")

    with pytest.raises(HTTPException) as exc:
        await checker({"role": "user", "id": "123"})
    assert exc.value.status_code == 403
    assert "insufficient" in exc.value.detail.lower()


def test_role_hierarchy():
    from shared.auth import ROLE_HIERARCHY

    assert ROLE_HIERARCHY["user"] == 0
    assert ROLE_HIERARCHY["staff"] == 1
    assert ROLE_HIERARCHY["manager"] == 2
