import pytest


@pytest.mark.asyncio
async def test_list_books_empty(book_client):
    resp = await book_client.get("/books")
    assert resp.status_code == 200
    data = resp.json()
    assert data["items"] == []
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_create_book_staff(book_client, staff_token):
    resp = await book_client.post(
        "/books",
        json={"title": "Test Book", "author": "Test Author", "total_copies": 3},
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Test Book"
    assert data["author"] == "Test Author"
    assert data["total_copies"] == 3
    assert data["available_copies"] == 3
    assert data["categories"] == []


@pytest.mark.asyncio
async def test_create_book_with_isbn(book_client, staff_token):
    resp = await book_client.post(
        "/books",
        json={
            "title": "ISBN Book",
            "author": "Author",
            "isbn": "978-3-16-148410-0",
        },
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 201
    assert resp.json()["isbn"] == "978-3-16-148410-0"


@pytest.mark.asyncio
async def test_create_book_unauthorized(book_client, user_token):
    resp = await book_client.post(
        "/books",
        json={"title": "Test Book", "author": "Test Author"},
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_create_book_no_auth(book_client):
    resp = await book_client.post(
        "/books",
        json={"title": "Test Book", "author": "Test Author"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_get_book(book_client, staff_token):
    create_resp = await book_client.post(
        "/books",
        json={"title": "Get Me", "author": "Author"},
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    book_id = create_resp.json()["id"]

    resp = await book_client.get(f"/books/{book_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "Get Me"
    assert data["author"] == "Author"


@pytest.mark.asyncio
async def test_get_book_not_found(book_client):
    resp = await book_client.get("/books/nonexistent-id")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_book(book_client, staff_token):
    create_resp = await book_client.post(
        "/books",
        json={"title": "Original", "author": "Author"},
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    book_id = create_resp.json()["id"]

    resp = await book_client.put(
        f"/books/{book_id}",
        json={"title": "Updated Title"},
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "Updated Title"


@pytest.mark.asyncio
async def test_update_book_not_found(book_client, staff_token):
    resp = await book_client.put(
        "/books/nonexistent-id",
        json={"title": "Nope"},
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_book(book_client, staff_token):
    create_resp = await book_client.post(
        "/books",
        json={"title": "Delete Me", "author": "Author"},
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    book_id = create_resp.json()["id"]

    resp = await book_client.delete(
        f"/books/{book_id}",
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 200

    get_resp = await book_client.get(f"/books/{book_id}")
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_book_not_found(book_client, staff_token):
    resp = await book_client.delete(
        "/books/nonexistent-id",
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_list_books_with_search(book_client, staff_token):
    for title in ["Alpha Book", "Beta Book", "Gamma Book"]:
        await book_client.post(
            "/books",
            json={"title": title, "author": "Author"},
            headers={"Authorization": f"Bearer {staff_token}"},
        )

    resp = await book_client.get("/books?search=Alpha")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "Alpha Book"


@pytest.mark.asyncio
async def test_list_books_filter_by_author(book_client, staff_token):
    await book_client.post(
        "/books",
        json={"title": "Book A", "author": "Alice"},
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    await book_client.post(
        "/books",
        json={"title": "Book B", "author": "Bob"},
        headers={"Authorization": f"Bearer {staff_token}"},
    )

    resp = await book_client.get("/books?author=Alice")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["items"][0]["author"] == "Alice"


@pytest.mark.asyncio
async def test_list_books_filter_available(book_client, staff_token):
    await book_client.post(
        "/books",
        json={"title": "Avail", "author": "A", "total_copies": 1},
        headers={"Authorization": f"Bearer {staff_token}"},
    )

    resp = await book_client.get("/books?available=true")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_books_filter_by_category(book_client, staff_token):
    await book_client.post(
        "/books",
        json={"title": "Sci Fi", "author": "A", "categories": ["Science"]},
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    await book_client.post(
        "/books",
        json={"title": "Fantasy", "author": "B", "categories": ["Fantasy"]},
        headers={"Authorization": f"Bearer {staff_token}"},
    )

    resp = await book_client.get("/books?category=Science")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "Sci Fi"


@pytest.mark.asyncio
async def test_list_books_pagination(book_client, staff_token):
    for i in range(5):
        await book_client.post(
            "/books",
            json={"title": f"Book {i}", "author": "Author"},
            headers={"Authorization": f"Bearer {staff_token}"},
        )

    resp = await book_client.get("/books?page=1&per_page=2")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) == 2
    assert data["total"] == 5
    assert data["page"] == 1
    assert data["per_page"] == 2


@pytest.mark.asyncio
async def test_create_book_with_categories(book_client, staff_token):
    resp = await book_client.post(
        "/books",
        json={
            "title": "Categorized Book",
            "author": "Author",
            "categories": ["Fiction", "Science"],
        },
        headers={"Authorization": f"Bearer {staff_token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert set(data["categories"]) == {"Fiction", "Science"}
