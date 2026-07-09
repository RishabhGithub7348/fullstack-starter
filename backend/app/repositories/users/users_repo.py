from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.users import Users
from app.repositories.users.users_interface import UsersInterface


class UsersRepo(UsersInterface):
    async def create(self, db: AsyncSession, entity: Users) -> Users:
        db.add(entity)
        await db.flush()
        return entity

    async def get_by_id(self, db: AsyncSession, user_id: int) -> Users | None:
        result = await db.execute(select(Users).where(Users.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_pid(self, db: AsyncSession, user_pid: str) -> Users | None:
        result = await db.execute(select(Users).where(Users.user_pid == user_pid))
        return result.scalar_one_or_none()

    async def get_by_email(self, db: AsyncSession, email: str) -> Users | None:
        result = await db.execute(select(Users).where(Users.email == email))
        return result.scalar_one_or_none()

    async def update(self, db: AsyncSession, user_id: int, values: dict) -> None:
        await db.execute(update(Users).where(Users.id == user_id).values(**values))
