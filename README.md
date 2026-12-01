# Full-Stack Starter

A production-shaped starter you clone for a new product. It ships **auth only** — email
sign-up + verification, multi-step login, sessions, logout — on an architecture built to
scale to dozens of features without reshaping anything.

- **Backend** — FastAPI + async SQLAlchemy + Postgres. Layered: `Controller → Service → Repository → Entity`.
- **Frontend** — Next.js (App Router) + React Query + Tailwind v4. Feature-sliced, with a BFF proxy.

```
fullstack-starter/
  backend/    FastAPI API + auth
  frontend/   Next.js app + auth UI
  README.md   ← you are here
```

---

## 1. Run it

**Backend**
```bash
cd backend
poetry install
cp .env.example .env          # set DATABASE_URL + JWT_SECRET_KEY (openssl rand -hex 32)
# run migrations 001..004 against your Postgres (psql or a SQL console)
poetry run uvicorn main:app --reload --port 8000
```

**Frontend**
```bash
cd frontend
pnpm install                  # or npm install
cp .env.example .env.local    # GATEWAY_URL=http://localhost:8000
pnpm dev                      # http://localhost:3000
```

Sign up → the verification code is printed to the **backend console** (`EMAIL_MODE=dev`) →
enter it → you land on `/workspace`.

---

## 2. The mental model

### One request, end to end
```
Browser ──/api/v1/*──▶ Next.js BFF proxy ──▶ FastAPI ──▶ Service ──▶ Repository ──▶ Postgres
   ▲          (app/api/[...path])                │
   └───────────  httponly session cookie  ───────┘
```

The browser **never** calls FastAPI directly. It calls its own origin (`/api/v1/*`); the
Next proxy (`lib/api/proxy.ts`) forwards the request — and the session cookie — to the
backend, and forwards any refreshed cookie back. This means: same-origin cookies, no CORS
in prod, and one place to add gateway concerns (timeouts, tracing).

### Auth in one paragraph
A **JWT** (15 min) rides in an httponly cookie and carries `{user_pid, session_pid}`. The
real source of truth is the **`sessions` DB row** (30 days), checked on every protected
request — so revoking a session (logout) takes effect on the *next* request. When the JWT
expires but the session is still valid, it's silently re-minted (see `AppContextMiddleware`
+ `get_auth_context`). Passwords are bcrypt-hashed. Public ids (`usr_…`, `ses_…`) are ULIDs;
the integer PK never leaves the DB.

---

## 3. Backend anatomy

```
app/
  app/          bootstrap (application.py) + ALL routes (url_mappings.py)
  config/       one settings class per domain (pydantic-settings, env-driven)
  constants/    prefixes, roles, status, provider codes
  controllers/  HTTP handlers — thin: parse request → call a service → return envelope
  services/     business logic (interface + impl)
  repositories/ DB access (interface + impl) — the ONLY layer that touches SQLAlchemy
  entities/     SQLAlchemy models
  models/       Pydantic request DTOs + AppError types + AppContext
  middleware/   AppContextMiddleware (cookie → request.state, silent refresh)
  validators/   get_auth_context / get_admin_context + response helpers
  providers/    the global registry — every service/repo instance lives here
  db/           async engine + get_db (one transaction per request)
```

**Layer rules (keep these and the codebase stays legible):**
- A **controller** never touches the DB and holds no logic. It calls a service and returns
  `return_success_response(...)`.
- A **service** holds all rules and calls repositories via `providers`. It raises typed
  `AppError`s (`ValidationError`, `NotFoundError`, …) — never returns HTTP.
- A **repository** is the only place with `select()/update()`. One per table/aggregate.
- Everything wires through **`providers`** (`app/providers/interface.py`) — no ad-hoc `new`.
- Every response is `{ success, data, errors }`. Every error carries an `error_type`.

### Why interfaces on services & repos?
Each service/repo has an `*_interface.py` (ABC) + impl. It documents the contract, makes
swapping implementations (e.g. a fake repo in tests) trivial, and keeps call sites honest.

---

## 4. Frontend anatomy

```
app/
  (auth)/       public routes: login, signup, verify-email  (+ atmospheric layout)
  (app)/        protected routes: server-gated in layout.tsx, then client pages
    _lib/       getServerUser — server-side session check before any HTML
    _components/ AuthHydrator — seeds the server user into React Query
  api/[...path] the BFF catch-all proxy (no per-endpoint code needed)
  layout.tsx    root: Providers + Toaster + no-flash theme script
components/
  ui/           design-system primitives (button, input, label, …)
  ds/           branded bits (logo)
features/
  auth/         a self-contained vertical slice ↓
    api/        React Query hooks (queries + mutations) + cache keys
    schemas/    zod schemas = the single source of runtime + TS types
    hooks/      useAuth()
    components/  AuthSessionListener (global 401 → /login)
    types.ts    feature types
    index.ts    the ONLY public surface — import from "@/features/auth"
lib/
  api/          axios client (unwraps the envelope), proxy, auth-events bus
  query/        React Query client factory (server + browser safe)
  env.*.ts      zod-validated env (server vs client split)
  types/        shared API types
config/         site + nav metadata
```

**Two auth gates, on purpose:**
1. **Server gate** — `(app)/layout.tsx` calls `getServerUser()` and `redirect("/login")`
   before sending any dashboard HTML. Authoritative.
2. **Client reaction** — `AuthSessionListener` listens for any `401` (emitted by the axios
   interceptor) and bounces to `/login`. Handles sessions that die mid-visit.

**Feature-slice rule:** everything a feature owns lives under `features/<name>/`, and the
rest of the app imports it **only** through `features/<name>/index.ts`. Pages stay thin.

---

## 5. How to add a new feature (the part that "scales")

Say you're adding **Projects**. Touch these files, in order — each layer is a small,
predictable edit and nothing else in the app needs to change.

### Backend
1. `migrations/005_create_projects_table.sql` — the table (+ a `pro` prefix in `constants/prefixes.py`).
2. `entities/projects.py` — the SQLAlchemy model (copy `entities/sessions.py` as a shape).
3. `repositories/projects/` — `projects_interface.py` + `projects_repo.py` (queries only).
4. `services/projects/` — `projects_serv_interface.py` + `projects_serv.py` (rules; raise `AppError`s).
5. `models/projects.py` — Pydantic request DTOs.
6. `controllers/projects/projects_controller.py` — thin handlers taking `ctx = Depends(get_auth_context)`.
7. Register the repo + service in `providers/interface.py`.
8. Map the routes in `app/url_mappings.py`.

> Admin-only endpoint? Depend on `get_admin_context` instead of `get_auth_context` — the
> role gate is already written (`validators/auth_validator.py`).

### Frontend
1. `features/projects/schemas/project.schema.ts` — zod schema + inferred types.
2. `features/projects/api/` — `keys.ts` + query/mutation hooks (copy `features/auth/api`).
3. `features/projects/index.ts` — export the public surface.
4. `app/(app)/projects/page.tsx` — the page (already protected by the `(app)` gate).
5. Add a nav entry in `config/nav.ts`.

No new proxy code, no new auth wiring, no CORS changes. That's the point.

---

## 6. What's intentionally NOT here

Stripped to keep the starter clean — add per project: OAuth/social login (the
`auth_providers` table + provider-code enum are already scaffolded for it), password reset,
admin user management, file storage, rate limiting, tests, and CI. The layering above is
designed so each drops into its own slice.

---

## 7. Conventions cheat-sheet

| Thing | Rule |
|---|---|
| Public ids | `{prefix}_{ulid}` — `usr_…`, `ses_…`. Integer PK stays in the DB. |
| API shape | Always `{ success, data, errors }`; errors carry `error_type`. |
| Errors (backend) | Raise a typed `AppError` subclass; never return raw HTTP from services. |
| Errors (frontend) | `catch` → `isApiError(e)` → `e.message`; 401s auto-redirect. |
| DB access | Only in `repositories/`. Services call repos via `providers`. |
| New env var | Add to the right `config/*.py` **and** `.env.example` (backend) or `lib/env.*.ts` (frontend). |
| Talking to the backend | Only via `apiClient` (browser) or the BFF proxy. Never a direct fetch to `GATEWAY_URL` from the browser. |

---

## About

Built and maintained by [Rishabh Maurya](https://buildkodiq.com/team/rishabh-maurya) at **[BuildKodiq](https://buildkodiq.com)**, a two-engineer studio building AI agents, workflow automation and Next.js + FastAPI products. This is the base we start client MVPs from.

Need it extended into your product (billing, multi-tenancy, background jobs, AI features)? See [MVP development](https://buildkodiq.com/services/mvp-development) or email hello@buildkodiq.com.
