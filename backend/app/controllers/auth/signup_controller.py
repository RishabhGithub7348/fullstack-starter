"""Email signup: create user + send OTP, then verify OTP -> session + cookie."""

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.config import Cookie, Session
from app.db.connect import get_db
from app.models.auth import EmailSignupRequest, ResendVerificationRequest, VerifyEmailRequest
from app.providers.interface import providers
from app.services.email.email_serv import send_otp_email
from app.validators.response_writer import return_success_response


def _set_session_cookie(response, token: str) -> None:
    response.set_cookie(
        key=Cookie.cookie_name,
        value=token,
        httponly=True,
        secure=Cookie.cookie_secure,
        samesite=Cookie.cookie_samesite,
        path="/",
        max_age=Session.session_expire_days * 24 * 60 * 60,
    )


async def signup_with_email(body: EmailSignupRequest, db: AsyncSession = Depends(get_db)):
    await providers.Auth.signup_with_email(db, body.email, body.password, body.first_name, body.last_name)
    code = await providers.Auth.send_verification_otp(db, body.email)
    await send_otp_email(body.email, code)
    return return_success_response(200, {"message": "Verification code sent to your email", "email": body.email})


async def verify_email(body: VerifyEmailRequest, request: Request, db: AsyncSession = Depends(get_db)):
    user = await providers.Auth.verify_email_otp(db, body.email, body.code)
    session = await providers.Sessions.create(
        db,
        user_id=user.id,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    token = providers.Jwt.create_access_token(user.user_pid, session.session_pid)
    resp = return_success_response(200, {
        "user_pid": user.user_pid, "email": user.email, "full_name": user.full_name, "is_new_user": True,
    })
    _set_session_cookie(resp, token)
    return resp


async def resend_verification(body: ResendVerificationRequest, db: AsyncSession = Depends(get_db)):
    # Silently no-ops for unknown / already-verified emails (no enumeration / spam).
    await providers.Auth.resend_verification_otp(db, body.email)
    return return_success_response(200, {
        "message": "If a verification is pending for this email, a new code has been sent.",
        "email": body.email,
    })
