"""Extracts auth data from the JWT cookie into request.state and writes the
silently-refreshed cookie back onto the response.

This runs on EVERY request (even public ones) and never rejects — it only
populates context. Rejection is the job of `get_auth_context`.
"""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.config.config import Cookie, Session
from app.models.context import AppAuthData
from app.providers.interface import providers


class AppContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        auth_data = AppAuthData()
        token = request.cookies.get(Cookie.cookie_name)
        if token:
            try:
                payload = providers.Jwt.decode_access_token_allow_expired(token)
                auth_data.user_pid = payload.get("user_pid", "")
                auth_data.session_pid = payload.get("session_pid", "")
            except Exception:
                pass
        request.state.auth_data = auth_data

        response = await call_next(request)

        new_token = getattr(request.state, "new_token", None)
        if new_token:
            response.set_cookie(
                key=Cookie.cookie_name,
                value=new_token,
                httponly=True,
                secure=Cookie.cookie_secure,
                samesite=Cookie.cookie_samesite,
                path="/",
                max_age=Session.session_expire_days * 24 * 60 * 60,
            )
        return response
