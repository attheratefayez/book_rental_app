# Book Rental API — Full Reference

**Base URL**: `http://localhost:8000`

All requests and responses use JSON. Dates are ISO 8601 strings. IDs are UUID4 strings.

---

## Authentication

### How it works

1. User logs in → receives `access_token` (expires in 30 min) + `refresh_token` (expires in 7 days)
2. Every authenticated request includes the `access_token` as a Bearer header:

```
Authorization: Bearer <access_token>
```

3. When `access_token` expires, the client uses `refresh_token` to get a new one
4. On 401 response, the UI should redirect to login

### Role hierarchy

| Role | Permissions |
|------|-------------|
| `user` | Browse books, rent books (if verified), view own rentals |
| `staff` | All user permissions + manage books (CRUD), process returns |
| `manager` | All staff permissions + manage staff accounts (create/deactivate) |

---

## Error format

All errors follow this shape:

```json
{
  "detail": "Human-readable error message"
}
```

HTTP status codes:
- `400` — Bad request (invalid input, duplicate email, etc.)
- `401` — Unauthorized (bad credentials or expired token)
- `403` — Forbidden (wrong role for the action)
- `404` — Not found

---

## Auth Service

### `POST /auth/signup`

Register a new user. Creates an unverified account and a verification token.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123",
  "full_name": "John Doe"
}
```

**Success (201):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "user",
  "created_at": "2026-06-01T12:00:00+00:00",
  "is_verified": false
}
```

**Errors:** 400 — Email already registered

---

### `POST /auth/verify_email`

Verify email using the token received after signup.

**Request:**
```json
{
  "token": "550e8400-e29b-41d4-a716-446655440001"
}
```

**Success (200):**
```json
{
  "message": "Email verified successfully"
}
```

**Errors:** 400 — Invalid or expired token

---

### `POST /auth/login`

Authenticate and receive JWT tokens.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Success (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Errors:** 401 — Incorrect email or password / Email not yet verified

---

## Book Service

### `GET /books`

List books with optional search and filters.

**Query parameters** (all optional):

| Parameter | Type | Example | Description |
|-----------|------|---------|-------------|
| `search` | string | `?search=dune` | Search by title or author |
| `author` | string | `?author=asimov` | Filter by author |
| `category` | string | `?category=sci-fi` | Filter by category name |
| `available` | bool | `?available=true` | Only show books with stock |
| `page` | int | `?page=1` | Page number (default: 1) |
| `per_page` | int | `?per_page=20` | Items per page (default: 20) |

**Success (200):**
```json
{
  "items": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440010",
      "title": "Dune",
      "author": "Frank Herbert",
      "isbn": "978-0441172719",
      "description": "Set on the desert planet Arrakis...",
      "categories": ["sci-fi", "adventure"],
      "total_copies": 5,
      "available_copies": 3,
      "created_at": "2026-06-01T12:00:00+00:00"
    }
  ],
  "total": 42,
  "page": 1,
  "per_page": 20
}
```

**No auth required.**

---

### `GET /books/{id}`

Get a single book's details.

**Success (200):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440010",
  "title": "Dune",
  "author": "Frank Herbert",
  "isbn": "978-0441172719",
  "description": "Set on the desert planet Arrakis...",
  "categories": ["sci-fi", "adventure"],
  "total_copies": 5,
  "available_copies": 3,
  "created_at": "2026-06-01T12:00:00+00:00",
  "updated_at": "2026-06-01T12:00:00+00:00"
}
```

**Errors:** 404 — Book not found

**No auth required.**

---

### `POST /books`

Create a new book. **Staff or Manager only.**

**Request:**
```json
{
  "title": "Dune",
  "author": "Frank Herbert",
  "isbn": "978-0441172719",
  "description": "Set on the desert planet Arrakis...",
  "total_copies": 5,
  "categories": ["sci-fi", "adventure"]
}
```

**Success (201):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440010",
  "title": "Dune",
  "author": "Frank Herbert",
  "isbn": "978-0441172719",
  "description": "Set on the desert planet Arrakis...",
  "total_copies": 5,
  "available_copies": 5,
  "is_active": true,
  "created_at": "2026-06-01T12:00:00+00:00"
}
```

**Errors:** 403 — Insufficient permissions

---

### `PUT /books/{id}`

Update a book. **Staff or Manager only.** Send only the fields to change.

**Request:**
```json
{
  "title": "Dune (Revised Edition)",
  "total_copies": 10
}
```

**Success (200):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440010",
  "title": "Dune (Revised Edition)",
  "author": "Frank Herbert",
  "total_copies": 10,
  "available_copies": 8,
  "updated_at": "2026-06-02T12:00:00+00:00"
}
```

**Errors:** 404 — Book not found, 403 — Insufficient permissions

---

### `DELETE /books/{id}`

Soft-delete a book (hides it from listings). **Staff or Manager only.**

**Success (200):**
```json
{
  "message": "Book deleted"
}
```

**Errors:** 404 — Book not found, 403 — Insufficient permissions

---

## Rental Service

### `POST /rentals`

Rent a book. **User, Staff, or Manager.** Book must be available.

**Request:**
```json
{
  "book_id": "550e8400-e29b-41d4-a716-446655440010",
  "days": 14
}
```

`days` must be between 1 and 30.

**Success (201):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440020",
  "book_id": "550e8400-e29b-41d4-a716-446655440010",
  "status": "active",
  "rented_at": "2026-06-01T12:00:00+00:00",
  "due_at": "2026-06-15T12:00:00+00:00"
}
```

**Errors:** 400 — Book not available / Invalid days / Email not verified, 404 — Book not found

---

### `PUT /rentals/{id}/return`

Process a book return. **Staff or Manager only.**

**Success (200):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440020",
  "status": "returned",
  "returned_at": "2026-06-10T12:00:00+00:00"
}
```

**Errors:** 404 — Rental not found, 403 — Insufficient permissions

---

### `GET /rentals/my`

Get the current user's rental history. **Authenticated.**

**Success (200):**
```json
{
  "items": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440020",
      "book_id": "550e8400-e29b-41d4-a716-446655440010",
      "book_title": "Dune",
      "status": "active",
      "rented_at": "2026-06-01T12:00:00+00:00",
      "due_at": "2026-06-15T12:00:00+00:00",
      "returned_at": null
    }
  ]
}
```

---

### `GET /rentals`

View all rentals. **Staff or Manager only.**

**Query parameters:**

| Parameter | Type | Example | Description |
|-----------|------|---------|-------------|
| `status` | string | `?status=active` | Filter: `active`, `returned`, `overdue` |
| `user_id` | string | `?user_id=uuid` | Filter by user |
| `overdue` | bool | `?overdue=true` | Only overdue rentals |

**Success (200):** Same shape as `/rentals/my` but across all users.

---

## Staff Management (Manager only)

### `POST /staff`

Create a staff account. **Manager only.**

**Request:**
```json
{
  "email": "staff@example.com",
  "password": "securepassword123",
  "full_name": "Staff Member"
}
```

**Success (201):** Returns the created user with `role: "staff"`.

---

### `GET /staff`

List all staff accounts. **Manager only.**

---

### `DELETE /staff/{id}`

Deactivate a staff account (soft-delete). **Manager only.**

---

## UI flows

### Registration & Login

```
Signup → Show "Check your email" screen
  → User clicks verification link
  → Redirect to login
  → Login → Store JWT → Redirect to home
```

### Browsing & Renting

```
Browse books (no auth needed)
  → Click book → See details + availability
  → "Rent" button → Login required
  → Select days (1–30) → Confirm
  → Rental confirmed → See in "My Rentals"
```

### Staff actions

```
Staff login → Dashboard
  → Add/edit/delete books
  → View all rentals
  → Mark books as returned
```
