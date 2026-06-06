# Book Rental UI

Modern React frontend for the Book Rental application, built with Vite, TypeScript, Tailwind CSS, and shadcn/ui.

## Architecture

```
┌─────────────┐     /api/*     ┌──────────────┐
│  Frontend   │ ────────────── │   Backend    │
│  (Nginx 80) │ ◀──────────── │  (FastAPI)   │
└─────────────┘    proxy pass  └──────────────┘
```

The frontend is served by **Nginx** on port `80`. All `/api/*` requests are proxied to the backend container at `http://backend:8000`. This eliminates CORS issues in production.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | React 18 |
| Build | Vite 6 |
| Language | TypeScript |
| Routing | React Router v6 |
| Styling | Tailwind CSS |
| Components | shadcn/ui (Radix UI primitives) |
| Server State | TanStack Query |
| Auth | JWT with automatic token refresh |
| HTTP | Axios with interceptors |

## Roles

| Role | Description |
|------|-------------|
| **User** | Browse books, rent (if verified), view own rentals |
| **Staff** | All user permissions + CRUD books, process returns, view all rentals |
| **Manager** | All staff permissions + manage staff accounts |
| **Admin** | System-level dashboard (separate, standalone panel) |

All roles use the **same login page**. After authentication, users are redirected to their role-specific dashboard.

## Routes

### Public (no auth required)
| Path | Page |
|------|------|
| `/` | Landing page with hero, search, and features |
| `/login` | Unified login |
| `/signup` | Registration |
| `/verify-email?token=` | Email verification |
| `/books` | Browse and search books |
| `/books/:id` | Book details + rent option |

### User (role: `user`)
| Path | Page |
|------|------|
| `/dashboard` | User dashboard with active rentals and book recommendations |
| `/rentals` | My rental history |

### Staff (roles: `staff`, `manager`)
| Path | Page |
|------|------|
| `/staff/dashboard` | Overview with system stats |
| `/staff/books` | Book management table (CRUD) |
| `/staff/books/new` | Create new book |
| `/staff/books/:id/edit` | Edit book |
| `/staff/rentals` | All rentals with return processing |

### Manager (role: `manager`)
| Path | Page |
|------|------|
| `/manager/dashboard` | Extended overview with staff count |
| `/manager/staff` | Staff account management |

### Admin (role: `admin`)
| Path | Page |
|------|------|
| `/admin` | Dark-themed admin panel with system stats, service health, recent events |

## Getting Started

### Prerequisites

- Docker and Docker Compose

### Run with Docker Compose

```bash
# From the project root (book_rental_app/)
docker compose up --build
```

The frontend will be available at `http://localhost`.

### Development (without Docker)

If you prefer to run the frontend directly:

```bash
cd ui
npm install
npm run dev
```

The dev server starts on `http://localhost:5173` with API proxy to `http://localhost:8000`.

## Project Structure

```
ui/
├── Dockerfile              # Multi-stage build (Node → Nginx)
├── nginx.conf              # Nginx config with API proxy + SPA fallback
├── package.json
├── vite.config.ts
├── tailwind.config.ts
├── src/
│   ├── main.tsx            # App entry
│   ├── router.tsx          # All routes with role protection
│   ├── index.css           # Tailwind + CSS variables + gradient utilities
│   ├── api/                # Axios client + endpoint modules
│   ├── components/
│   │   ├── ui/             # shadcn/ui primitives
│   │   ├── layout/         # Role-specific layouts
│   │   ├── auth/           # Auth form components
│   │   ├── books/          # Book display components
│   │   ├── rentals/        # Rental components
│   │   ├── staff/          # Staff management components
│   │   └── shared/         # ProtectedRoute, RoleGate, etc.
│   ├── context/            # AuthContext (JWT management)
│   ├── hooks/              # Custom hooks
│   ├── pages/              # Page components grouped by role
│   └── types/              # TypeScript interfaces
```

## Auth Flow

1. User logs in via `POST /api/auth/login`
2. JWT tokens (`access_token` + `refresh_token`) stored in AuthContext
3. Axios interceptor attaches `Authorization: Bearer <token>` to all requests
4. On 401 response, interceptor attempts `POST /api/auth/refresh`
5. If refresh fails, user is logged out and redirected to `/login`

## Design

- **Color palette**: Deep indigo primary, warm amber accent, cream backgrounds
- **Layouts**: Each role has a distinct sidebar layout
- **Admin panel**: Completely different dark theme with glass-morphism cards
- **Gradients**: Hero sections use indigo-to-amber gradients with SVG pattern overlays
