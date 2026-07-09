"""All route definitions in one place. Add a controller function, then wire it
here — this is the single map of the HTTP surface."""

from fastapi import FastAPI

from app.controllers.auth.login_controller import check_email, login
from app.controllers.auth.logout_controller import logout, logout_all
from app.controllers.auth.signup_controller import resend_verification, signup_with_email, verify_email
from app.controllers.health_controller import get_status
from app.controllers.users.users_controller import get_me, get_my_sessions, revoke_session


def map_urls(app: FastAPI) -> None:
    # Health
    app.get("/status", tags=["health"])(get_status)

    # Auth — email signup + verification
    app.post("/api/v1/auth/signup", tags=["auth"])(signup_with_email)
    app.post("/api/v1/auth/verify-email", tags=["auth"])(verify_email)
    app.post("/api/v1/auth/resend-verification", tags=["auth"])(resend_verification)

    # Auth — multi-step email login
    app.post("/api/v1/auth/check-email", tags=["auth"])(check_email)
    app.post("/api/v1/auth/login", tags=["auth"])(login)

    # Auth — logout
    app.post("/api/v1/auth/logout", tags=["auth"])(logout)
    app.post("/api/v1/auth/logout-all", tags=["auth"])(logout_all)

    # Users (require a session cookie)
    app.get("/api/v1/users/me", tags=["users"])(get_me)
    app.get("/api/v1/users/me/sessions", tags=["users"])(get_my_sessions)
    app.delete("/api/v1/users/me/sessions/{session_pid}", tags=["users"])(revoke_session)
