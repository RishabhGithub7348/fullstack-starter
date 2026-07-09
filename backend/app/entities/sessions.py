from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import INET
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.prefixes import PublicIdPrefixes
from app.entities.base import Base, IDMixin
from app.helpers.ids import generate_public_id


class Sessions(IDMixin, Base):
    __tablename__ = "sessions"

    session_pid: Mapped[str] = mapped_column(
        String(40), unique=True, nullable=False,
        default=lambda: generate_public_id(PublicIdPrefixes.SESSIONS),
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    ip_address: Mapped[str | None] = mapped_column(INET, nullable=True)
    user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default="now()")
    last_active_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default="now()")

    user = relationship("Users", back_populates="sessions")

    __table_args__ = (
        Index("idx_sessions_user_id", "user_id"),
        Index("idx_sessions_session_pid", "session_pid"),
        Index("idx_sessions_expires", "expires_at"),
    )
