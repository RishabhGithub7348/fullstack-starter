# Starter — Backend

FastAPI + SQLAlchemy (async) + Postgres. Layered architecture:
**Controller → Service → Repository → Entity**, with Pydantic `models/`, a global
`providers/` registry, and a `{success, data, errors}` response envelope.

## Layout

```
app/
  app/          bootstrap (application.py) + all routes (url_mappings.py)
  config/       one settings class per domain (pydantic-settings)
  constants/    prefixes, auth providers, roles, status
  controllers/  HTTP handlers — thin; parse request, call a service, return envelope
  services/     business logic (interface + impl): auth, jwt, session, email
  repositories/ DB queries (interface + impl): users, sessions, auth_providers, email_verifications
  entities/     SQLAlchemy models
  models/       Pydantic request DTOs + AppError classes + AppContext
  middleware/   AppContextMiddleware (cookie -> request.state, silent JWT refresh)
  validators/   get_auth_context / get_admin_context + response helpers
  providers/    global service/repo registry
  db/           async engine + get_db
migrations/     raw SQL, run in order
```

## Setup

```bash
poetry install
cp .env.example .env          # fill DATABASE_URL + JWT_SECRET_KEY (openssl rand -hex 32)
# run migrations 001..004 against your Postgres DB (psql or a SQL console)
poetry run uvicorn main:app --reload --port 8000
```

Docs at http://localhost:8000/docs · health at http://localhost:8000/status

## Auth flow

1. `POST /api/v1/auth/signup` → create user (unverified) + send OTP (dev mode logs it to the console).
2. `POST /api/v1/auth/verify-email` → verify OTP → create session + set httponly cookie.
3. `POST /api/v1/auth/check-email` → `next_step` = not_found | verify | password (drives the login UI).
4. `POST /api/v1/auth/login` → email + password → session + cookie.
5. `GET /api/v1/users/me` → current user (the frontend's auth heartbeat).
6. `POST /api/v1/auth/logout` / `logout-all` → revoke session(s), clear cookie.

JWT (15 min) carries `{user_pid, session_pid}`; the DB `sessions` row (30 days) is the
source of truth, checked on every request for **instant logout**.

See the repo-root `README.md` for how to add a new feature end-to-end.
