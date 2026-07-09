from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.auth_providers import AuthProviders
from app.repositories.auth_providers.auth_providers_interface import AuthProvidersInterface


class AuthProvidersRepo(AuthProvidersInterface):
    async def create(self, db: AsyncSession, entity: AuthProviders) -> AuthProviders:
        db.add(entity)
        await db.flush()
        return entity

    async def get_by_provider(self, db: AsyncSession, provider: str, provider_user_id: str) -> AuthProviders | None:
        result = await db.execute(
            select(AuthProviders).where(
                AuthProviders.provider == provider,
                AuthProviders.provider_user_id == provider_user_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_user_id(self, db: AsyncSession, user_id: int) -> list[AuthProviders]:
        result = await db.execute(select(AuthProviders).where(AuthProviders.user_id == user_id))
        return list(result.scalars().all())
