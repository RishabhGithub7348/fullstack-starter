from datetime import datetime, timezone

from sqlalchemy import BigInteger, DateTime, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.prefixes import PublicIdPrefixes
from app.entities.base import Base, IDMixin
from app.helpers.ids import generate_public_id


class AuthProviders(IDMixin, Base):
    """One row per linked login method. Lets a single user attach email +
    Google + ... later without schema changes."""

    __tablename__ = "auth_providers"

    auth_provider_pid: Mapped[str] = mapped_column(
        String(40), unique=True, nullable=False,
        default=lambda: generate_public_id(PublicIdPrefixes.AUTH_PROVIDERS),
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    provider_user_id: Mapped[str] = mapped_column(String(255), nullable=False)
    provider_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    provider_metadata: Mapped[dict] = mapped_column(JSONB, default=dict)
    linked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    user = relationship("Users", back_populates="auth_providers")

    __table_args__ = (
        UniqueConstraint("provider", "provider_user_id", name="uq_provider_provider_user_id"),
        Index("idx_auth_providers_user_id", "user_id"),
    )
