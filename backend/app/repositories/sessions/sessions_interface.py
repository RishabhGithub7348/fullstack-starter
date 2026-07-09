from abc import ABC, abstractmethod

from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.sessions import Sessions


class SessionsInterface(ABC):
    @abstractmethod
    async def create(self, db: AsyncSession, entity: Sessions) -> Sessions: ...
    @abstractmethod
    async def get_active_by_pid(self, db: AsyncSession, session_pid: str) -> Sessions | None: ...
    @abstractmethod
    async def get_all_active_by_user(self, db: AsyncSession, user_id: int) -> list[Sessions]: ...
    @abstractmethod
    async def revoke_by_pid(self, db: AsyncSession, session_pid: str) -> None: ...
    @abstractmethod
    async def revoke_all_by_user(self, db: AsyncSession, user_id: int) -> int: ...
