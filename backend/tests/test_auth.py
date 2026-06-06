import pytest


@pytest.mark.asyncio
async def test_signup_success(auth_client):
    resp = await auth_client.post(
        "/auth/signup",
        json={"email": "user@example.com", "password": "pass123", "full_name": "Alice"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "user@example.com"
    assert data["is_verified"] is False
    assert data["role"] == "user"
    assert data["full_name"] == "Alice"
    assert "id" in data


@pytest.mark.asyncio
async def test_signup_duplicate_email(auth_client):
    await auth_client.post(
        "/auth/signup",
        json={"email": "dup@example.com", "password": "pass123", "full_name": "Dup"},
    )
    resp = await auth_client.post(
        "/auth/signup",
        json={"email": "dup@example.com", "password": "pass456", "full_name": "Dup2"},
    )
    assert resp.status_code == 400
    assert "already registered" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_signup_invalid_email(auth_client):
    resp = await auth_client.post(
        "/auth/signup",
        json={"email": "not-an-email", "password": "pass123", "full_name": "Bad"},
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_verify_email_invalid_token(auth_client):
    resp = await auth_client.post(
        "/auth/verify_email", json={"token": "invalid-token"}
    )
    assert resp.status_code == 400
    assert "invalid" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_verify_email_success(auth_client):
    from auth_service.service import async_session_factory as auth_session
    from auth_service.models import VerificationToken

    await auth_client.post(
        "/auth/signup",
        json={"email": "verify@test.com", "password": "pass123", "full_name": "Verify"},
    )
    async with auth_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(VerificationToken).order_by(VerificationToken.expires_at.desc())
        )
        token = result.scalar_one().token

    resp = await auth_client.post(
        "/auth/verify_email", json={"token": token}
    )
    assert resp.status_code == 200
    assert "verified" in resp.json().lower()


@pytest.mark.asyncio
async def test_login_unverified_user(auth_client):
    await auth_client.post(
        "/auth/signup",
        json={"email": "unverified@test.com", "password": "pass123", "full_name": "Un"},
    )
    resp = await auth_client.post(
        "/auth/login", json={"email": "unverified@test.com", "password": "pass123"}
    )
    assert resp.status_code == 401
    assert "not yet verified" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_login_success(auth_client):
    from auth_service.service import async_session_factory as auth_session
    from auth_service.models import VerificationToken

    await auth_client.post(
        "/auth/signup",
        json={"email": "login@test.com", "password": "pass123", "full_name": "Login"},
    )
    async with auth_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(VerificationToken).order_by(VerificationToken.expires_at.desc())
        )
        token = result.scalar_one().token

    await auth_client.post("/auth/verify_email", json={"token": token})
    resp = await auth_client.post(
        "/auth/login", json={"email": "login@test.com", "password": "pass123"}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_login_wrong_password(auth_client):
    resp = await auth_client.post(
        "/auth/login", json={"email": "noone@test.com", "password": "wrong"}
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_email(auth_client):
    resp = await auth_client.post(
        "/auth/login", json={"email": "doesnotexist@test.com", "password": "pass123"}
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_full_auth_flow(auth_client):
    signup = await auth_client.post(
        "/auth/signup",
        json={
            "email": "full@test.com",
            "password": "pass123",
            "full_name": "Full Flow",
        },
    )
    assert signup.status_code == 200

    from auth_service.service import async_session_factory as auth_session
    from auth_service.models import VerificationToken

    async with auth_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(VerificationToken).order_by(VerificationToken.expires_at.desc())
        )
        token = result.scalar_one().token

    verify = await auth_client.post(
        "/auth/verify_email",
        json={"token": token},
    )
    assert verify.status_code == 200

    login = await auth_client.post(
        "/auth/login", json={"email": "full@test.com", "password": "pass123"}
    )
    assert login.status_code == 200
    tokens = login.json()


@pytest.mark.asyncio
async def test_refresh_invalid_token(auth_client):
    resp = await auth_client.post(
        "/auth/refresh",
        json={"refresh_token": "bad-token"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_refresh_success(auth_client):
    from auth_service.service import async_session_factory as auth_session
    from auth_service.models import VerificationToken

    await auth_client.post(
        "/auth/signup",
        json={
            "email": "refresh@test.com",
            "password": "pass123",
            "full_name": "Refresh",
        },
    )
    async with auth_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(VerificationToken).order_by(VerificationToken.expires_at.desc())
        )
        token = result.scalar_one().token

    await auth_client.post("/auth/verify_email", json={"token": token})
    login = await auth_client.post(
        "/auth/login", json={"email": "refresh@test.com", "password": "pass123"}
    )
    refresh_token = login.json()["refresh_token"]

    resp = await auth_client.post(
        "/auth/refresh", json={"refresh_token": refresh_token}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
