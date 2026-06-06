# Book Rental App — Architecture

## Overview

Service-based architecture. 5 FastAPI services, Redis pub/sub for async events, SQLite3 for persistence.

---

## Table of Contents

- [Requirements](#requirements)
- [Architecture Diagram](#architecture-diagram)
- [Services](#services)
- [Events](#events)
- [ADRs](#adrs)
  - [ADR-001: Service-Based Architecture](#adr-001-service-based-architecture-with-event-bus)
  - [ADR-002: SQLite3 for Persistence](#adr-002-sqlite3-for-persistence)
  - [ADR-003: Redis Pub/Sub](#adr-003-redis-pubsub-for-event-bus)
  - [ADR-004: Payments as Optional Adapter](#adr-004-payments-as-optional-adapter)
- [Database Schema](#database-schema)
- [Project Structure](#project-structure)
- [Risks](#risks)

---

## Requirements

### Functional

| ID | Requirement |
|----|------------|
| F1 | User registration with email verification |
| F2 | Login/logout with JWT |
| F3 | Browse books with search/filter |
| F4 | Rent a book for n days (1–30) |
| F5 | Return a book |
| F6 | Staff can manage books (CRUD) |
| F7 | Manager can manage staff accounts |
| F8 | Role-based access: User → Staff → Manager |
| F9 | Overdue rental tracking |
| F10 | Payments — deferred, adapter pattern ready |

### Non-Functional

| Category | Target |
|----------|--------|
| Performance | API response < 200ms p95 |
| Consistency | Strong for rentals (no double-book) |
| Availability | 99.5% |
| Security | JWT, bcrypt, email verify, RBAC |

---

## Architecture Diagram

```
                    Client (API Consumer)
                           │ HTTPS
                           ▼
                   API Gateway (FastAPI)
              Auth Middleware · Rate Limit · Route
                   ┌──────────┬───────────┐
                   ▼          ▼           ▼
              ┌────────┐ ┌────────┐ ┌──────────┐
              │  Auth  │ │  Book  │ │  Rental  │
              │  Svc   │ │  Svc   │ │   Svc    │
              └───┬────┘ └───┬────┘ └────┬─────┘
                  │          │           │
                  └──────────┴───────────┘
                             │
                        ┌────▼─────┐
                        │  Redis   │
                        │ Event Bus│
                        └────┬─────┘
                             │
                             │  
                        ┌────▼───────┐
                        │Notification│
                        │   Svc      │
                        └────┬───────┘
                             │
                             ▼
                        ┌──────────┐
                        │  Emails  │
                        └──────────┘
      
              ┌────────┐ ┌────────┐ ┌──────────┐
              │auth.db │ │books.db│ │rentals.db│
              │ SQLite │ │ SQLite │ │  SQLite  │
              └────────┘ └────────┘ └──────────┘
```

---

## Services

| Service | Role | DB | Dependencies |
|---------|------|----|--------------|
| **API Gateway** | Entry point, JWT validate, route | None | Auth Svc (HTTP) |
| **Auth Service** | Register/verify/login, RBAC | `auth.db` | Redis (emit events) |
| **Book Service** | Book CRUD, inventory, search | `books.db` | Redis (consume) |
| **Rental Service** | Rent/return, overdue tracking | `rentals.db` | Redis (emit events) |
| **Notification Service** | Emails (verify, confirm, overdue) | None | Redis (consume) |

---

## Events

| Event | Producer | Consumers | Payload |
|-------|----------|-----------|---------|
| `user.registered` | Auth Svc | Notification Svc | `{user_id, email, name}` |
| `user.verified` | Auth Svc | — | `{user_id, email}` |
| `rental.created` | Rental Svc | Book Svc, Notification Svc | `{rental_id, user_id, book_id, due_at}` |
| `rental.returned` | Rental Svc | Book Svc | `{rental_id, book_id}` |
| `rental.overdue` | Rental Svc | Notification Svc | `{rental_id, user_id, book_id, days_overdue}` |

---

## ADRs

### ADR-001: Service-Based Architecture with Event Bus

**Context**: Need service boundaries for independent deployability; medium scale doesn't warrant Kubernetes.

**Decision**: Deploy as separate Docker containers. Synchronous calls via HTTP (internal), async via Redis pub/sub.

**Consequences**:
- + Clean boundaries, easy to extract to microservices later
- + Single repo simplifies CI/CD
- + Event-driven decoupling
- — HTTP inter-service latency
- — Eventual consistency for some operations

---

### ADR-002: SQLite3 for Persistence

**Context**: Need ACID transactions for rental integrity. Small-to-medium scale. Minimal ops overhead desired.

**Decision**: SQLite3 in WAL mode, one file per service (`auth.db`, `books.db`, `rentals.db`). aiosqlite async driver.

**Alternatives**:
- **PostgreSQL**: More scalable, but adds ops complexity (separate server process)
- **MySQL**: Similar to PG, heavier than needed

**Consequences**:
- + Zero ops (file-based, no server)
- + ACID compliance
- + Simple backups (copy files)
- — Single writer (WAL allows concurrent reads, fine at this scale)
- — No native UUID or ENUM types (use TEXT in Python)

---

### ADR-003: Redis Pub/Sub for Event Bus

**Context**: Need async event-driven communication. No durable replay needed yet.

**Decision**: Redis pub/sub. Consumer idempotency via event ID dedup.

**Alternatives**: RabbitMQ (heavier), Kafka (overkill).

**Consequences**:
- + Simple, zero new infra beyond Redis
- — No message persistence if consumer down
- — No replay (acceptable now)

---

### ADR-004: Payments as Optional Adapter

**Context**: Payments undecided. Don't want to re-architect later.

**Decision**: `PaymentProvider` abstract class in Rental Service. Default `NoopPaymentProvider` approves all. Swap to Stripe/etc later.

---

## Database Schema

### auth_db — `users`

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT (UUID) | PK |
| email | TEXT | UNIQUE, NOT NULL |
| password_hash | TEXT | NOT NULL |
| full_name | TEXT | |
| role | TEXT | 'user'\|'staff'\|'manager' |
| is_verified | INTEGER | 0 or 1 |
| managed_by | TEXT | FK→users (staff→manager) |
| created_at | TEXT (ISO8601) | |
| updated_at | TEXT (ISO8601) | |

### auth_db — `verification_tokens`

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT (UUID) | PK |
| user_id | TEXT | FK→users |
| token | TEXT | UNIQUE |
| expires_at | TEXT (ISO8601) | |
| used_at | TEXT (ISO8601) | nullable |

### books_db — `books`

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT (UUID) | PK |
| title | TEXT | |
| author | TEXT | |
| isbn | TEXT | |
| description | TEXT | |
| total_copies | INTEGER | |
| available_copies | INTEGER | |
| version | INTEGER | optimistic lock |
| is_active | INTEGER | soft delete |
| created_by | TEXT | staff user ID |
| created_at | TEXT (ISO8601) | |
| updated_at | TEXT (ISO8601) | |

### books_db — `categories`

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT (UUID) | PK |
| name | TEXT | UNIQUE |

### books_db — `book_categories`

| Column | Type | Notes |
|--------|------|-------|
| book_id | TEXT | FK→books |
| category_id | TEXT | FK→categories |

### rentals_db — `rentals`

| Column | Type | Notes |
|--------|------|-------|
| id | TEXT (UUID) | PK |
| user_id | TEXT | |
| book_id | TEXT | |
| rented_at | TEXT (ISO8601) | |
| due_at | TEXT (ISO8601) | |
| returned_at | TEXT (ISO8601) | nullable |
| status | TEXT | 'active'\|'returned'\|'overdue' |
| processed_by | TEXT | staff who processed return |
| created_at | TEXT (ISO8601) | |

---

## Project Structure

```
backend/
├── docker-compose.yml
├── pyproject.toml
├── docs/
│   └── architecture.md
├── gateway/
│   ├── main.py
│   ├── middleware/
│   └── router.py
├── auth_service/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── service.py
│   ├── api.py
│   └── tests/
├── book_service/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── service.py
│   ├── api.py
│   └── tests/
├── rental_service/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── service.py
│   ├── api.py
│   ├── overdue_check.py
│   └── tests/
├── notification_service/
│   ├── main.py
│   ├── email_provider.py
│   ├── consumer.py
│   └── tests/
└── shared/
    ├── __init__.py
    ├── config.py
    ├── database.py
    ├── events.py
    └── auth.py
```

## Risks

| Risk | Mitigation |
|------|------------|
| Double-rent same book | Optimistic locking on `available_copies` |
| Missed events (consumer down) | Retry queue in Notification Svc; log failures |
| SQLite write contention | WAL mode; rare at this scale |
| Overdue detection missed | Daily cron check + query filter |
| Email delivery failure | Retry + log |
