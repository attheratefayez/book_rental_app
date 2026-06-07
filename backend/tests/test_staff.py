import pytest


@pytest.mark.asyncio
async def test_create_staff_success(main_client, manager_token):
    token, _ = manager_token
    resp = await main_client.post(
        "/staff",
        json={
            "email": "newstaff@test.com",
            "password": "StaffPass123",
            "full_name": "New Staff",
            "manager_password": "ManagerPass123",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "newstaff@test.com"
    assert data["full_name"] == "New Staff"
    assert data["role"] == "staff"
    assert data["is_verified"] is False


@pytest.mark.asyncio
async def test_create_staff_wrong_manager_password(main_client, manager_token):
    token, _ = manager_token
    resp = await main_client.post(
        "/staff",
        json={
            "email": "staff2@test.com",
            "password": "StaffPass123",
            "full_name": "Staff 2",
            "manager_password": "wrong-password",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 403
    assert "incorrect" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_create_staff_not_manager(main_client, user_token):
    resp = await main_client.post(
        "/staff",
        json={
            "email": "staff3@test.com",
            "password": "StaffPass123",
            "full_name": "Staff 3",
            "manager_password": "anything",
        },
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 403
    assert "insufficient" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_create_staff_no_auth(main_client):
    resp = await main_client.post(
        "/staff",
        json={
            "email": "staff4@test.com",
            "password": "StaffPass123",
            "full_name": "Staff 4",
            "manager_password": "whatever",
        },
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_list_staff(main_client, manager_token):
    token, _ = manager_token
    resp = await main_client.get(
        "/staff",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_list_staff_unauthorized(main_client, user_token):
    resp = await main_client.get(
        "/staff",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_update_staff(main_client, manager_token):
    token, _ = manager_token
    create = await main_client.post(
        "/staff",
        json={
            "email": "updatable@test.com",
            "password": "Pass123",
            "full_name": "Original Name",
            "manager_password": "ManagerPass123",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    staff_id = create.json()["id"]

    resp = await main_client.put(
        f"/staff/{staff_id}",
        json={"full_name": "Updated Name", "is_verified": True},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["full_name"] == "Updated Name"
    assert data["is_verified"] is True


@pytest.mark.asyncio
async def test_update_staff_not_found(main_client, manager_token):
    token, _ = manager_token
    resp = await main_client.put(
        "/staff/nonexistent-id",
        json={"full_name": "Nope"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_staff(main_client, manager_token):
    token, _ = manager_token
    create = await main_client.post(
        "/staff",
        json={
            "email": "deletable@test.com",
            "password": "Pass123",
            "full_name": "Deletable",
            "manager_password": "ManagerPass123",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    staff_id = create.json()["id"]

    resp = await main_client.delete(
        f"/staff/{staff_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert "deleted" in resp.json()["message"].lower()

    # Soft delete — record still in DB but hidden from list
    from sqlalchemy import select
    from auth_service.models import User
    from staff_service.api import async_session_factory
    async with async_session_factory() as session:
        u = await session.get(User, staff_id)
        assert u is not None
        assert u.is_deleted is True

    # List should not include deleted staff
    list_resp = await main_client.get("/staff", headers={"Authorization": f"Bearer {token}"})
    ids = [s["id"] for s in list_resp.json()]
    assert staff_id not in ids


@pytest.mark.asyncio
async def test_delete_staff_not_found(main_client, manager_token):
    token, _ = manager_token
    resp = await main_client.delete(
        "/staff/nonexistent-id",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 404
