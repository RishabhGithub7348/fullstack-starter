from app.models.context import AppContext
from app.providers.interface import providers
from app.validators.auth_validator import get_auth_context
from app.validators.response_writer import return_success_response
from fastapi import Depends


async def get_me(ctx: AppContext = Depends(get_auth_context)):
    user = ctx.user
    return return_success_response(200, {
        "user_pid": user.user_pid,
        "email": user.email,
        "email_verified": user.email_verified,
        "full_name": user.full_name,
        "avatar_url": user.avatar_url,
        "auth_provider": user.auth_provider,
        "has_password": user.password_hash is not None,
        "status": user.status,
        "role": user.role,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    })


async def get_my_sessions(ctx: AppContext = Depends(get_auth_context)):
    sessions = await providers.Sessions.get_user_sessions(ctx.db, ctx.auth_data.user_id)
    return return_success_response(200, {
        "sessions": [
            {
                "session_pid": s.session_pid,
                "ip_address": str(s.ip_address) if s.ip_address else None,
                "user_agent": s.user_agent,
                "is_active": s.is_active,
                "expires_at": str(s.expires_at),
                "last_active_at": str(s.last_active_at),
                "is_current": s.session_pid == ctx.auth_data.session_pid,
            }
            for s in sessions
        ],
        "total": len(sessions),
    })


async def revoke_session(session_pid: str, ctx: AppContext = Depends(get_auth_context)):
    await providers.Sessions.revoke(ctx.db, session_pid)
    return return_success_response(200, {"message": "Session revoked"})
