from fastapi import Depends, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.config import Cookie
from app.db.connect import get_db
from app.models.context import AppContext
from app.providers.interface import providers
from app.validators.auth_validator import get_auth_context
from app.validators.response_writer import return_success_response


async def logout(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    try:
        ctx = await get_auth_context(request, db)
        await providers.Sessions.revoke(ctx.db, ctx.auth_data.session_pid)
    except Exception:
        pass  # session may already be invalid — still clear the cookie
    response.delete_cookie(key=Cookie.cookie_name, path="/")
    return return_success_response(200, {"message": "Logged out successfully"})


async def logout_all(response: Response, ctx: AppContext = Depends(get_auth_context)):
    count = await providers.Sessions.revoke_all(ctx.db, ctx.auth_data.user_id)
    response.delete_cookie(key=Cookie.cookie_name, path="/")
    return return_success_response(200, {"message": f"Logged out from {count} device(s)"})
