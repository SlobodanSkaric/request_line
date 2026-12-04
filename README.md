# RequestLine

Async FastAPI service for internal request intake and approval workflows (expenses, equipment, system access, and similar). HTTP stays thin; business rules live in services; PostgreSQL is the source of truth. The design leaves room for async processing (Kafka), caching (Redis), and a later pluggable AI analyzer without changing the public API shape.

## Features (current)

- **Domain model**: users, request types, requests, status history, refresh tokens
- **Registration**: `POST /users`
- **Health**: `GET /health`, `GET /health/db`
- **Auth foundation** (service + security ready; HTTP routes next):
  - Short-lived JWT access tokens
  - Opaque refresh tokens stored as SHA-256 hashes in Postgres
  - Refresh rotation and reuse detection
- **Migrations**: Alembic, sync driver for DDL; app uses SQLAlchemy 2 async + asyncpg

## Planned

- `POST /auth/login`, `/auth/refresh`, `/auth/logout`, `GET /users/me`
- Request CRUD and decision endpoints behind Bearer auth
- Redis (cache / short-lived idempotency helpers)
- Kafka + transactional outbox for background policy workers
- Pluggable `RequestAnalyzer` (rules first, AI later)

## Stack

| Layer | Choice |
| --- | --- |
| API | FastAPI, Pydantic v2 |
| ORM | SQLAlchemy 2 (async) |
| DB | PostgreSQL |
| Migrations | Alembic + psycopg2 |
| Passwords | pwdlib (Argon2) |
| Access tokens | PyJWT (HS256) |
| Refresh tokens | `secrets` + SHA-256, DB-backed |

## Project layout

```text
fastapi81/
├── alembic/                 # migrations (env loads Settings + models)
├── app/
│   ├── main.py              # app factory, lifespan, exception handlers
│   ├── api/                 # HTTP routers
│   ├── core/                # settings, security
│   ├── db/                  # engine, session, Base, mixins
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # request/response DTOs
│   └── services/            # domain logic (no HTTP)
├── .env.example
├── alembic.ini
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.12+ (developed on 3.14)
- PostgreSQL 14+
- Virtualenv recommended

## Setup

```bash
cd fastapi81
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` at least with Postgres credentials and a strong secret:

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=requestline
POSTGRES_PASSWORD=change-me
POSTGRES_DB=requestline

SECRET_KEY=generate-with-python-secrets-token-urlsafe-32
ACCESS_TOKEN_EXPIRE_MINUTES=5
REFRESH_TOKEN_EXPIRE_MINUTES=45
JWT_ALGORITHM=HS256
```

Generate a secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Create the database role/DB if needed, then migrate:

```bash
alembic upgrade head
alembic check
```

## Run

```bash
source venv/bin/activate
fastapi dev app/main.py
```

- API docs: `http://127.0.0.1:8000/docs`
- Health: `GET /health`
- DB ping: `GET /health/db`

### Register a user

```bash
curl -s -X POST http://127.0.0.1:8000/users \
  -H 'Content-Type: application/json' \
  -d '{
    "email": "ana@example.com",
    "full_name": "Ana Example",
    "password": "secret123"
  }'
```

Password hashes are never returned. Duplicate email → `409`.

## Architecture notes

- **Settings** via `pydantic-settings` (`.env`); secrets have no code defaults.
- **Sessions**: one `AsyncSession` per request (`Depends`); services commit when they own the unit of work.
- **Errors**: domain exceptions in `app/services/exceptions.py` mapped to HTTP in `main.py` (`404`, `409`, `422`, `403`, `401`).
- **Requests domain**: status transitions enforced in the service layer; history rows written in the same transaction as status changes.
- **Optimistic locking**: `requests.version` via SQLAlchemy `version_id_col`.
- **Auth model**: access JWT for API calls; refresh token only as a hash in `refresh_tokens` (rotation sets `revoked_at` / `replaced_by_id`).

## Migrations

```bash
alembic revision --autogenerate -m "describe change"
# review the file, then:
alembic upgrade <current>:head --sql   # optional dry-run SQL
alembic upgrade head
alembic check
```

Do not rewrite applied revisions; ship fixes as new migrations.

## Development tips

- Prefer `ruff check` / `ruff format` on `app/` and `alembic/`.
- Keep `import app.models` in `alembic/env.py` (needed for autogenerate; mark `# noqa: F401` if the linter complains).
- Never name a route function the same as an imported service function (name shadowing → recursion).

## License

Private / unpublished unless you add a license later.
