"""Request context — bundles auth data, DB session, and the resolved user.

`AppContext` is what every protected controller receives via
`Depends(get_auth_context)`. Add fields here as your app grows.
"""

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.users import Users


@dataclass
class AppAuthData:
    """Extracted from the JWT cookie + the DB session row."""
    user_id: int = 0
    user_pid: str = ""
    session_id: int = 0
    session_pid: str = ""


@dataclass
class AppContext:
    auth_data: AppAuthData
    db: AsyncSession
    user: Users | None = None
    new_token: str | None = None  # set when the JWT was silently refreshed
