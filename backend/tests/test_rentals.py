import pytest


@pytest.fixture
async def rental_client():
    from rental_service.main import app
    from httpx import ASGITransport, AsyncClient

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.mark.asyncio
async def test_rent_book(rental_client, user_token):
    resp = await rental_client.post(
        "/rentals",
        json={"book_id": "book-1", "days": 7},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["book_id"] == "book-1"
    assert data["status"] == "active"
    assert "rented_at" in data
    assert "due_at" in data


@pytest.mark.asyncio
async def test_rent_book_no_auth(rental_client):
    resp = await rental_client.post(
        "/rentals",
        json={"book_id": "book-1", "days": 7},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_rent_book_invalid_days_zero(rental_client, user_token):
    resp = await rental_client.post(
        "/rentals",
        json={"book_id": "book-1", "days": 0},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_rent_book_invalid_days_over_limit(rental_client, user_token):
    resp = await rental_client.post(
        "/rentals",
        json={"book_id": "book-1", "days": 31},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_my_rentals(rental_client, user_token):
    await rental_client.post(
        "/rentals",
        json={"book_id": "book-1", "days": 7},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    await rental_client.post(
        "/rentals",
        json={"book_id": "book-2", "days": 14},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    resp = await rental_client.get(
        "/rentals/my",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) == 2


@pytest.mark.asyncio
async def test_return_book(rental_client, user_token, staff_token):
    rent_resp = await rental_client.post(
        "/rentals",
        json={"book_id": "book-1", "days": 7},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    rental_id = rent_resp.json()["id"]

    resp = await rental_client.put(
        f"/rentals/{rental_id}/return",
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "returned"
    assert "returned_at" in data


@pytest.mark.asyncio
async def test_return_book_not_found(rental_client, staff_token):
    resp = await rental_client.put(
        "/rentals/nonexistent/return",
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_return_book_unauthorized(rental_client, user_token, staff_token):
    rent_resp = await rental_client.post(
        "/rentals",
        json={"book_id": "book-1", "days": 7},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    rental_id = rent_resp.json()["id"]

    resp = await rental_client.put(
        f"/rentals/{rental_id}/return",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_all_rentals_staff(rental_client, user_token, staff_token):
    await rental_client.post(
        "/rentals",
        json={"book_id": "book-1", "days": 7},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    resp = await rental_client.get(
        "/rentals",
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) >= 1


@pytest.mark.asyncio
async def test_all_rentals_unauthorized(rental_client, user_token):
    resp = await rental_client.get(
        "/rentals",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_all_rentals_filter_by_status(rental_client, user_token, staff_token):
    await rental_client.post(
        "/rentals",
        json={"book_id": "book-1", "days": 7},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    resp = await rental_client.get(
        "/rentals?status=active",
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    for item in data["items"]:
        assert item["status"] == "active"


@pytest.mark.asyncio
async def test_all_rentals_filter_overdue(rental_client, user_token, staff_token):
    resp = await rental_client.get(
        "/rentals?overdue=true",
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_rent_book_unverified_user(rental_client):
    from auth_service.service import create_access_token

    token = create_access_token(user_id="unverified-user", role="user", is_verified=False)

    resp = await rental_client.post(
        "/rentals",
        json={"book_id": "book-1", "days": 7},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 400
    assert "verified" in resp.text.lower()
