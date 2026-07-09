from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.config import Session as SessionConfig
from app.entities.sessions import Sessions
from app.services.session.session_serv_interface import SessionInterface


class SessionService(SessionInterface):
    async def create(self, db: AsyncSession, user_id: int, ip_address: str | None, user_agent: str | None) -> Sessions:
        from app.providers.interface import providers
        entity = Sessions(
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=datetime.now(timezone.utc) + timedelta(days=SessionConfig.session_expire_days),
        )
        return await providers.SessionsRepo.create(db, entity)

    async def get_active(self, db: AsyncSession, session_pid: str) -> Sessions | None:
        from app.providers.interface import providers
        return await providers.SessionsRepo.get_active_by_pid(db, session_pid)

    async def get_user_sessions(self, db: AsyncSession, user_id: int) -> list[Sessions]:
        from app.providers.interface import providers
        return await providers.SessionsRepo.get_all_active_by_user(db, user_id)

    async def revoke(self, db: AsyncSession, session_pid: str) -> None:
        from app.providers.interface import providers
        await providers.SessionsRepo.revoke_by_pid(db, session_pid)

    async def revoke_all(self, db: AsyncSession, user_id: int) -> int:
        from app.providers.interface import providers
        return await providers.SessionsRepo.revoke_all_by_user(db, user_id)
