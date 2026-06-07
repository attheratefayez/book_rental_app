import pytest


@pytest.mark.asyncio
async def test_list_users_empty(main_client, manager_token):
    token, _ = manager_token
    resp = await main_client.get(
        "/users",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_list_users_unauthorized(main_client, user_token):
    resp = await main_client.get(
        "/users",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_list_users_no_auth(main_client):
    resp = await main_client.get("/users")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_list_users_includes_created_user(main_client, manager_token, auth_client):
    token, _ = manager_token
    await auth_client.post(
        "/auth/signup",
        json={"email": "regular@test.com", "password": "Pass123", "full_name": "Regular User"},
    )

    resp = await main_client.get(
        "/users",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    emails = [u["email"] for u in data]
    assert "regular@test.com" in emails


@pytest.mark.asyncio
async def test_update_user(main_client, manager_token, auth_client):
    token, _ = manager_token
    signup = await auth_client.post(
        "/auth/signup",
        json={"email": "updatable@test.com", "password": "Pass123", "full_name": "Original"},
    )
    user_id = signup.json()["id"]

    resp = await main_client.put(
        f"/users/{user_id}",
        json={"full_name": "Updated User", "is_verified": True},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["full_name"] == "Updated User"
    assert data["is_verified"] is True


@pytest.mark.asyncio
async def test_update_user_not_found(main_client, manager_token):
    token, _ = manager_token
    resp = await main_client.put(
        "/users/nonexistent-id",
        json={"full_name": "Nope"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_user_unauthorized(main_client, user_token):
    resp = await main_client.put(
        "/users/some-id",
        json={"full_name": "Nope"},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 403
