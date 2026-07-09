from abc import ABC, abstractmethod

from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.sessions import Sessions


class SessionInterface(ABC):
    @abstractmethod
    async def create(self, db: AsyncSession, user_id: int, ip_address: str | None, user_agent: str | None) -> Sessions: ...
    @abstractmethod
    async def get_active(self, db: AsyncSession, session_pid: str) -> Sessions | None: ...
    @abstractmethod
    async def get_user_sessions(self, db: AsyncSession, user_id: int) -> list[Sessions]: ...
    @abstractmethod
    async def revoke(self, db: AsyncSession, session_pid: str) -> None: ...
    @abstractmethod
    async def revoke_all(self, db: AsyncSession, user_id: int) -> int: ...
