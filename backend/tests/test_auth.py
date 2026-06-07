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


@pytest.mark.asyncio
async def test_get_me_no_auth(auth_client):
    resp = await auth_client.get("/auth/me")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_get_me_success(auth_client):
    from auth_service.service import async_session_factory as auth_session
    from auth_service.models import VerificationToken

    await auth_client.post(
        "/auth/signup",
        json={"email": "me@test.com", "password": "pass123", "full_name": "Me"},
    )
    async with auth_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(VerificationToken).order_by(VerificationToken.expires_at.desc())
        )
        token = result.scalar_one().token

    await auth_client.post("/auth/verify_email", json={"token": token})
    login = await auth_client.post(
        "/auth/login", json={"email": "me@test.com", "password": "pass123"}
    )
    access_token = login.json()["access_token"]

    resp = await auth_client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "me@test.com"
    assert data["full_name"] == "Me"
    assert data["role"] == "user"


@pytest.mark.asyncio
async def test_update_profile_success(auth_client):
    from auth_service.service import async_session_factory as auth_session
    from auth_service.models import VerificationToken
    from auth_service.service import hash_password

    await auth_client.post(
        "/auth/signup",
        json={"email": "update@test.com", "password": "Pass123", "full_name": "Before"},
    )
    async with auth_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(VerificationToken).order_by(VerificationToken.expires_at.desc())
        )
        vt = result.scalar_one().token

        # Also set a known password hash directly so we know current_password
        from auth_service.models import User
        user_result = await session.execute(
            select(User).where(User.email == "update@test.com")
        )
        db_user = user_result.scalar_one()
        db_user.password_hash = hash_password("MyPassword")
        await session.commit()

    await auth_client.post("/auth/verify_email", json={"token": vt})
    login = await auth_client.post(
        "/auth/login", json={"email": "update@test.com", "password": "MyPassword"}
    )
    access_token = login.json()["access_token"]

    resp = await auth_client.put(
        "/auth/me",
        json={"current_password": "MyPassword", "full_name": "After"},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["full_name"] == "After"


@pytest.mark.asyncio
async def test_update_profile_wrong_password(auth_client):
    from auth_service.service import async_session_factory as auth_session
    from auth_service.models import VerificationToken
    from auth_service.service import hash_password

    await auth_client.post(
        "/auth/signup",
        json={"email": "wrongpw@test.com", "password": "RealPass", "full_name": "Test"},
    )
    async with auth_session() as session:
        from sqlalchemy import select
        from auth_service.models import User

        user_result = await session.execute(
            select(User).where(User.email == "wrongpw@test.com")
        )
        db_user = user_result.scalar_one()
        db_user.password_hash = hash_password("RealPass")
        await session.commit()

    async with auth_session() as session:
        result = await session.execute(
            select(VerificationToken).order_by(VerificationToken.expires_at.desc())
        )
        vt = result.scalar_one().token

    await auth_client.post("/auth/verify_email", json={"token": vt})
    login = await auth_client.post(
        "/auth/login", json={"email": "wrongpw@test.com", "password": "RealPass"}
    )
    access_token = login.json()["access_token"]

    resp = await auth_client.put(
        "/auth/me",
        json={"current_password": "WrongPass", "full_name": "Hacker"},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert resp.status_code == 400
    assert "incorrect" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_update_profile_no_password_allowed(auth_client):
    """Updating avatar_url without current_password should work (for avatar upload)."""
    from auth_service.service import async_session_factory as auth_session
    from auth_service.models import VerificationToken
    from auth_service.service import hash_password

    await auth_client.post(
        "/auth/signup",
        json={"email": "nopw@test.com", "password": "Pass123", "full_name": "NoPass"},
    )
    async with auth_session() as session:
        from sqlalchemy import select
        from auth_service.models import User

        user_result = await session.execute(
            select(User).where(User.email == "nopw@test.com")
        )
        db_user = user_result.scalar_one()
        db_user.password_hash = hash_password("Pass123")
        await session.commit()

    async with auth_session() as session:
        result = await session.execute(
            select(VerificationToken).order_by(VerificationToken.expires_at.desc())
        )
        vt = result.scalar_one().token

    await auth_client.post("/auth/verify_email", json={"token": vt})
    login = await auth_client.post(
        "/auth/login", json={"email": "nopw@test.com", "password": "Pass123"}
    )
    access_token = login.json()["access_token"]

    resp = await auth_client.put(
        "/auth/me",
        json={"avatar_url": "/uploads/avatars/test.jpg"},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["avatar_url"] == "/uploads/avatars/test.jpg"


@pytest.mark.asyncio
async def test_upload_avatar_rejects_non_image(auth_client):
    from auth_service.service import async_session_factory as auth_session
    from auth_service.models import VerificationToken
    from auth_service.service import hash_password

    await auth_client.post(
        "/auth/signup",
        json={"email": "avatar@test.com", "password": "Pass123", "full_name": "Avatar"},
    )
    async with auth_session() as session:
        from sqlalchemy import select
        from auth_service.models import User

        user_result = await session.execute(
            select(User).where(User.email == "avatar@test.com")
        )
        db_user = user_result.scalar_one()
        db_user.password_hash = hash_password("Pass123")
        await session.commit()

        result = await session.execute(
            select(VerificationToken).order_by(VerificationToken.expires_at.desc())
        )
        vt = result.scalar_one().token

    await auth_client.post("/auth/verify_email", json={"token": vt})
    login = await auth_client.post(
        "/auth/login", json={"email": "avatar@test.com", "password": "Pass123"}
    )
    access_token = login.json()["access_token"]

    resp = await auth_client.post(
        "/auth/me/avatar",
        files={"file": ("test.txt", b"not an image", "text/plain")},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert resp.status_code == 400
    assert "must be an image" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_upload_avatar_success(auth_client):
    from auth_service.service import async_session_factory as auth_session
    from auth_service.models import VerificationToken
    from auth_service.service import hash_password
    from PIL import Image
    import io

    await auth_client.post(
        "/auth/signup",
        json={"email": "img@test.com", "password": "Pass123", "full_name": "Image"},
    )
    async with auth_session() as session:
        from sqlalchemy import select
        from auth_service.models import User

        user_result = await session.execute(
            select(User).where(User.email == "img@test.com")
        )
        db_user = user_result.scalar_one()
        db_user.password_hash = hash_password("Pass123")
        await session.commit()

        result = await session.execute(
            select(VerificationToken).order_by(VerificationToken.expires_at.desc())
        )
        vt = result.scalar_one().token

    await auth_client.post("/auth/verify_email", json={"token": vt})
    login = await auth_client.post(
        "/auth/login", json={"email": "img@test.com", "password": "Pass123"}
    )
    access_token = login.json()["access_token"]

    img = Image.new("RGB", (200, 200), color="red")
    buf = io.BytesIO()
    img.save(buf, "PNG")
    buf.seek(0)

    resp = await auth_client.post(
        "/auth/me/avatar",
        files={"file": ("avatar.png", buf, "image/png")},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["avatar_url"] is not None
    assert data["avatar_url"].startswith("/uploads/avatars/")
    assert data["avatar_url"].endswith(".jpg")

