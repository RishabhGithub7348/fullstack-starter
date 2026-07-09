from datetime import datetime, timedelta, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.email_verifications import EmailVerifications


class EmailVerificationsRepo:
    async def create(self, db: AsyncSession, email: str, code: str, ttl_minutes: int = 15) -> EmailVerifications:
        entity = EmailVerifications(
            email=email,
            code=code,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes),
        )
        db.add(entity)
        await db.flush()
        return entity

    async def get_valid(self, db: AsyncSession, email: str, code: str) -> EmailVerifications | None:
        now = datetime.now(timezone.utc)
        result = await db.execute(
            select(EmailVerifications)
            .where(
                EmailVerifications.email == email,
                EmailVerifications.code == code,
                EmailVerifications.used.is_(False),
                EmailVerifications.expires_at > now,
            )
            .order_by(EmailVerifications.id.desc())
        )
        return result.scalars().first()

    async def mark_used(self, db: AsyncSession, verification_id: int) -> None:
        await db.execute(
            update(EmailVerifications).where(EmailVerifications.id == verification_id).values(used=True)
        )
