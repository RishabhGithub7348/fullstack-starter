"""Auth dependencies — resolve the JWT cookie into an AppContext.

Every protected request checks the session in the DB so logout is instant: flip
sessions.is_active = false and the next request fails immediately. The JWT is a
short-lived (15 min) bearer of {user_pid, session_pid}; the DB session row (30
days) is the real source of truth and is silently re-minted when the JWT expires.
"""

from fastapi import Depends, Request
from jose.exceptions import ExpiredSignatureError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.config import Cookie
from app.constants.user_roles import UserRole
from app.db.connect import get_db
from app.models.context import AppAuthData, AppContext
from app.models.error import AccountSuspendedError, AuthenticationError, ForbiddenError, SessionExpiredError
from app.providers.interface import providers


async def get_auth_context(request: Request, db: AsyncSession = Depends(get_db)) -> AppContext:
    token = request.cookies.get(Cookie.cookie_name)
    if not token:
        raise AuthenticationError("No session cookie found")

    new_token = None
    auth_data = AppAuthData()

    # Decode JWT — accept expired, since the session is the real source of truth.
    try:
        payload = providers.Jwt.decode_access_token(token)
        auth_data.user_pid = payload["user_pid"]
        auth_data.session_pid = payload["session_pid"]
    except ExpiredSignatureError:
        try:
            payload = providers.Jwt.decode_access_token_allow_expired(token)
            auth_data.user_pid = payload["user_pid"]
            auth_data.session_pid = payload["session_pid"]
        except (ValueError, KeyError):
            raise AuthenticationError("Invalid token")
        new_token = providers.Jwt.create_access_token(auth_data.user_pid, auth_data.session_pid)
    except (ValueError, KeyError):
        raise AuthenticationError("Invalid token")

    # Check the session is active in DB on every request (instant logout).
    session = await providers.Sessions.get_active(db, auth_data.session_pid)
    if not session:
        raise SessionExpiredError()
    auth_data.session_id = session.id
    auth_data.user_id = session.user_id

    user = await providers.Auth.get_user_by_pid(db, auth_data.user_pid)
    if not user:
        raise AuthenticationError("User not found")
    if not providers.Auth.is_user_active(user):
        raise AccountSuspendedError()

    if new_token:
        request.state.new_token = new_token

    return AppContext(auth_data=auth_data, db=db, user=user, new_token=new_token)


async def get_admin_context(ctx: AppContext = Depends(get_auth_context)) -> AppContext:
    """Role gate — example of composing on top of get_auth_context. Use it as a
    dependency on any admin-only route: `Depends(get_admin_context)`."""
    if getattr(ctx.user, "role", None) != UserRole.ADMIN:
        raise ForbiddenError("Admin access required")
    return ctx
