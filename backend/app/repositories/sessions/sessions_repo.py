from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.sessions import Sessions
from app.repositories.sessions.sessions_interface import SessionsInterface


class SessionsRepo(SessionsInterface):
    async def create(self, db: AsyncSession, entity: Sessions) -> Sessions:
        db.add(entity)
        await db.flush()
        return entity

    async def get_active_by_pid(self, db: AsyncSession, session_pid: str) -> Sessions | None:
        now = datetime.now(timezone.utc)
        result = await db.execute(
            select(Sessions).where(
                Sessions.session_pid == session_pid,
                Sessions.is_active.is_(True),
                Sessions.expires_at > now,
            )
        )
        return result.scalar_one_or_none()

    async def get_all_active_by_user(self, db: AsyncSession, user_id: int) -> list[Sessions]:
        result = await db.execute(
            select(Sessions)
            .where(Sessions.user_id == user_id, Sessions.is_active.is_(True))
            .order_by(Sessions.last_active_at.desc())
        )
        return list(result.scalars().all())

    async def revoke_by_pid(self, db: AsyncSession, session_pid: str) -> None:
        await db.execute(update(Sessions).where(Sessions.session_pid == session_pid).values(is_active=False))

    async def revoke_all_by_user(self, db: AsyncSession, user_id: int) -> int:
        result = await db.execute(
            update(Sessions).where(Sessions.user_id == user_id, Sessions.is_active.is_(True)).values(is_active=False)
        )
        return result.rowcount
