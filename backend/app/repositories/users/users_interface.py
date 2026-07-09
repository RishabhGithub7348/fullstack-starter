from abc import ABC, abstractmethod

from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.users import Users


class UsersInterface(ABC):
    @abstractmethod
    async def create(self, db: AsyncSession, entity: Users) -> Users: ...
    @abstractmethod
    async def get_by_id(self, db: AsyncSession, user_id: int) -> Users | None: ...
    @abstractmethod
    async def get_by_pid(self, db: AsyncSession, user_pid: str) -> Users | None: ...
    @abstractmethod
    async def get_by_email(self, db: AsyncSession, email: str) -> Users | None: ...
    @abstractmethod
    async def update(self, db: AsyncSession, user_id: int, values: dict) -> None: ...
