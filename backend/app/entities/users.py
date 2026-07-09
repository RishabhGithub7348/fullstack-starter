from sqlalchemy import Boolean, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.constants.prefixes import PublicIdPrefixes
from app.entities.base import Base, IDMixin, TimestampMixin
from app.helpers.ids import generate_public_id


class Users(IDMixin, TimestampMixin, Base):
    __tablename__ = "users"

    user_pid: Mapped[str] = mapped_column(
        String(40), unique=True, nullable=False,
        default=lambda: generate_public_id(PublicIdPrefixes.USERS),
    )
    # For OAuth users: the provider's user id. For email users: "email_{email}".
    provider_user_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    full_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    auth_provider: Mapped[str] = mapped_column(String(50), nullable=False)
    # NULL for OAuth-only users, filled for email/password users.
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active")
    role: Mapped[str] = mapped_column(String(20), default="member")  # admin | member
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)

    sessions = relationship("Sessions", back_populates="user", cascade="all, delete-orphan")
    auth_providers = relationship("AuthProviders", back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_users_user_pid", "user_pid"),
        Index("idx_users_status", "status"),
    )
