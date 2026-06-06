# Book Rental Backend

FastAPI application with service-based architecture using SQLite databases and Redis.

## Services

- **auth** — User registration, login, JWT tokens, email verification
- **books** — Book/Category CRUD with pagination and search
- **rentals** — Rent, return, overdue tracking, role-scoped queries
- **staff** — Manager-only staff account management (uses auth DB)
- **shared** — Common DB engine, JWT auth dependency, config

## Quick Start

```bash
uv sync
uv run uvicorn main:app --reload --port 8000
```

Requires Redis on `localhost:6379`.

## Databases

Created automatically on startup at `databases/`:
- `auth.db` — users, verification_tokens
- `books.db` — books, categories, book_categories
- `rentals.db` — rentals
