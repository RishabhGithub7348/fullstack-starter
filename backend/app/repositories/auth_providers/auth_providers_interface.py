from abc import ABC, abstractmethod

from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.auth_providers import AuthProviders


class AuthProvidersInterface(ABC):
    @abstractmethod
    async def create(self, db: AsyncSession, entity: AuthProviders) -> AuthProviders: ...
    @abstractmethod
    async def get_by_provider(self, db: AsyncSession, provider: str, provider_user_id: str) -> AuthProviders | None: ...
    @abstractmethod
    async def get_by_user_id(self, db: AsyncSession, user_id: int) -> list[AuthProviders]: ...
