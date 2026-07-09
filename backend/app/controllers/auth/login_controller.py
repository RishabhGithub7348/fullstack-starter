"""Multi-step email login: check-email -> (register | verify | password), then login."""

from fastapi import Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.config import Cookie, Session
from app.db.connect import get_db
from app.entities.users import Users
from app.models.auth import CheckEmailRequest, EmailLoginRequest
from app.providers.interface import providers
from app.validators.response_writer import return_success_response


async def _issue_session(db: AsyncSession, user: Users, request: Request) -> JSONResponse:
    session = await providers.Sessions.create(
        db,
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    token = providers.Jwt.create_access_token(user.user_pid, session.session_pid)
    resp = return_success_response(200, {
        "user_pid": user.user_pid, "email": user.email, "full_name": user.full_name, "role": user.role,
    })
    resp.set_cookie(
        key=Cookie.cookie_name, value=token, httponly=True, secure=Cookie.cookie_secure,
        samesite=Cookie.cookie_samesite, path="/", max_age=Session.session_expire_days * 24 * 60 * 60,
    )
    return resp


async def check_email(body: CheckEmailRequest, db: AsyncSession = Depends(get_db)):
    next_step = await providers.Auth.check_email_state(db, body.email)
    return return_success_response(200, {"email": body.email, "next_step": next_step})


async def login(body: EmailLoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    user = await providers.Auth.login_with_email(db, body.email, body.password)
    return await _issue_session(db, user, request)
