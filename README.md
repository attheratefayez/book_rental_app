# Book Rental App

Multi-role book rental platform with a React frontend and FastAPI backend, containerized with Docker.

![Book Rental UI](ui/book_rental_ui.png)

## Architecture

```
┌──────────┐   :80/api/*    ┌──────────┐  ┌───────┐
│  Nginx   │ ────────────── │ FastAPI  │──│ Redis │
│ (React)  │ ◀──────────── │ (Python) │  └───────┘
└──────────┘   proxy pass   └────┬─────┘
                                 │
                    ┌────────────┼────────────┐
                    ▼            ▼            ▼
                 auth.db    books.db    rentals.db
                 (SQLite)   (SQLite)    (SQLite)
```

The frontend is served by Nginx on port `80`. All `/api/*` requests proxy to the backend at `http://backend:8000`.

### Services

| Service | DB | Tables |
|---------|----|--------|
| Auth | `databases/auth.db` | users, verification_tokens |
| Books | `databases/books.db` | books, categories, book_categories |
| Rentals | `databases/rentals.db` | rentals |
| Staff | (uses auth.db) | users (role=staff) |
| Users | (uses auth.db) | users (role=user) |
| Config | (in-memory) | settings from shared/config.py |
| Notifications | (in-memory / Redis pub/sub) | — |

## Tech Stack

### Frontend
| Category | Technology |
|----------|-----------|
| Framework | React 18 with TypeScript |
| Build tool | Vite 6 |
| Styling | Tailwind CSS v4 |
| UI library | shadcn/ui (Radix UI primitives) |
| Routing | React Router v6 (lazy-loaded routes) |
| Server state | TanStack Query v5 |
| HTTP client | Axios with JWT auto-refresh interceptor |
| Forms | react-hook-form + Zod |
| Icons | Lucide React |
| Server | Nginx (static serving + API reverse proxy) |

### Backend
| Category | Technology |
|----------|-----------|
| Runtime | Python 3.13 |
| Framework | FastAPI |
| ORM | SQLAlchemy 2.x (async) |
| Database | SQLite via aiosqlite |
| Auth | JWT (python-jose) + bcrypt password hashing |
| Cache | Redis |
| Package manager | UV (uv sync / uv run) |
| Architecture | Service-based monolith (auth, books, rentals, staff) |

## Roles

| Role | Access |
|------|--------|
| **User** | Browse books, rent (verified users), view own rentals |
| **Staff** | CRUD books, process returns, view all rentals |
| **Manager** | Manage staff accounts, manage users, user dashboard |
| **Admin** | Full access to all features: books, rentals, users, staff, config, dark-themed panel |

Suspended users (≥3 overdue books) cannot rent but can log in, view fines, and return books. A $1/day fine accrues per overdue book. Admin can manually suspend/unsuspend any user or staff member.

All roles share the same login page; redirect happens server-side.

## Quick Start

### Option 1: Docker (recommended)

```bash
docker compose up --build
```

Frontend: `http://localhost`  
Backend API: `http://localhost:8000`  
Redis: `localhost:6379`

> **Note:** If Docker builds fail with network errors (ECONNRESET, timeout), retry the build — this is a transient Docker networking issue, not a code problem.

### Option 2: Standalone

Requires Redis running locally (`redis-server` or `docker run -d -p 6379:6379 redis:7-alpine`).

**Terminal 1 — Backend:**
```bash
cd backend
uv sync
uv run uvicorn main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd ui
npm install
npm run dev      # :5173, proxies /api → :8000
```

Open `http://localhost:5173` in the browser. The Vite dev server proxies `/api/*` to `http://localhost:8000`.

### Seeding Test Data

```bash
# Stop backend first (seed scripts need exclusive DB access)
docker compose stop backend

# Seed 5 users (2 managers, 3 staff)
docker compose run --rm backend uv run /app/seed_auth.py

# Seed ~300 books from Open Library API (20 categories)
docker compose run --rm backend uv run /app/seed_books.py

docker compose start backend
```

| Email | Password | Role |
|-------|----------|------|
| `admin@bookrental.com` | `admin123` | Admin |
| `manager1@bookrental.com` | `admin123` | Manager |
| `manager2@bookrental.com` | `admin123` | Manager |
| `staff1@bookrental.com` | `staff123` | Staff |
| `staff2@bookrental.com` | `staff123` | Staff |
| `staff3@bookrental.com` | `staff123` | Staff |

All seeded users have `is_verified=true` (no SMTP configured).

## Routes

### Public
| Path | Description |
|------|-------------|
| `/` | Landing page |
| `/login` | Unified login |
| `/signup` | Registration |
| `/verify-email` | Email verification |
| `/books` | Browse books |
| `/books/:id` | Book detail |

### User (`role: user`)
| Path | Description |
|------|-------------|
| `/dashboard` | Active rentals, stats, recommendations |
| `/rentals` | Rental history |

### Staff (`role: staff, manager`)
| Path | Description |
|------|-------------|
| `/staff/dashboard` | Overview with stats |
| `/staff/books` | Book CRUD table |
| `/staff/books/new` | Create book |
| `/staff/books/:id/edit` | Edit book |
| `/staff/rentals` | All rentals + return processing |

### Manager (`role: manager`)
| Path | Description |
|------|-------------|
| `/manager/dashboard` | Dashboard with staff count |
| `/manager/profile` | Edit own profile and avatar |
| `/manager/books` | Book CRUD table |
| `/manager/books/new` | Create book |
| `/manager/books/:id/edit` | Edit book |
| `/manager/rentals` | All rentals + return processing |
| `/manager/staff` | Create/edit/deactivate staff, suspend/unsuspend |
| `/manager/users` | Manage users, edit details, toggle verified |
| `/manager/users/:userId/rentals` | View a user's rental history |

### Admin (`role: admin`)
| Path | Description |
|------|-------------|
| `/admin` | System overview with revenue, return rate |
| `/admin/books` | Full book CRUD |
| `/admin/books/new` | Create book |
| `/admin/books/:id/edit` | Edit book |
| `/admin/rentals` | All rentals + return processing |
| `/admin/users` | User management, suspend, promote role, view rentals |
| `/admin/staff` | Staff management, suspend, deactivate |
| `/admin/profile` | Edit own profile and avatar |
| `/admin/config` | View system configuration |
| `/admin/users/:userId/rentals` | View a user's rental history |

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/signup` | — | Register |
| POST | `/auth/login` | — | Login (returns JWT) |
| POST | `/auth/refresh` | — | Refresh access token |
| GET | `/auth/me` | JWT | Current user profile |
| PUT | `/auth/me` | JWT | Update profile |
| POST | `/auth/me/avatar` | JWT | Upload avatar image |
| POST | `/auth/verify_email` | — | Verify email token |
| POST | `/staff` | manager | Create staff account |
| GET | `/staff` | manager | List staff accounts |
| PUT | `/staff/{id}` | manager | Update staff |
| DELETE | `/staff/{id}` | manager | Deactivate staff |
| GET | `/users` | manager | List users |
| PUT | `/users/{id}` | manager | Update user (name, email, password, verified) |
| POST | `/users/{id}/suspend` | manager | Suspend a user or staff |
| POST | `/users/{id}/unsuspend` | manager | Unsuspend a user or staff |
| PUT | `/users/{id}/role` | admin | Change user's role (user/staff/manager) |
| GET | `/config` | admin | Read system settings (fine rate, thresholds) |
| GET | `/books` | JWT | List/search books |
| GET | `/books/{id}` | JWT | Book detail |
| POST | `/books` | staff | Create book |
| PUT | `/books/{id}` | staff | Update book |
| DELETE | `/books/{id}` | staff | Soft-delete book |
| POST | `/rentals` | JWT | Rent a book |
| GET | `/rentals/my` | JWT | User's rentals |
| GET | `/rentals` | staff | All rentals (supports `?overdue=true`) |
| PUT | `/rentals/{id}/return` | staff | Process return |

## Auth Flow

1. Login returns `{ access_token, refresh_token }`
2. Access token (15 min) sent via `Authorization: Bearer` header
3. On 401, interceptor auto-refreshes via `/auth/refresh`
4. Refresh failure → logout + redirect to `/login`
5. Refresh token persists in localStorage for session restore

## Environment

| Variable | Default | Description |
|----------|---------|-------------|
| `JWT_SECRET_KEY` | `change_me_in_production` | JWT signing secret |
| `REDIS_URL` | `redis://redis:6379/0` | Redis connection |

## Project Structure

```
book_rental_app/
├── docker-compose.yml
├── backend/
│   ├── Dockerfile
│   ├── main.py              # App entry, includes all routers
│   ├── pyproject.toml
│   ├── shared/              # DB engine, JWT auth, config
│   ├── auth_service/        # User registration, login, JWT
│   ├── book_service/        # Book CRUD, categories
│   ├── rental_service/      # Rent, return, queries, fines, suspension
│   ├── staff_service/       # Staff account management
│   ├── users_service/       # User management
│   ├── config_service/     # System config read endpoint
│   ├── notification_service/ # Redis pub/sub email notifications
│   ├── seed_auth.py         # Seed 2 managers + 3 staff
│   └── seed_books.py        # Fetch 300 books from Open Library API
└── ui/
    ├── Dockerfile           # Multi-stage Node → Nginx
    ├── nginx.conf           # Proxy /api/* → backend:8000
    ├── vite.config.ts
    └── src/
        ├── api/             # Axios client + modules
        ├── components/      # shadcn/ui + layout + feature components
        ├── context/         # AuthContext (JWT)
        ├── hooks/           # Custom hooks
        ├── pages/           # Page components by role
        └── types/           # TypeScript interfaces
```
