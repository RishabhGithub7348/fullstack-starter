"""Database connection — async SQLAlchemy engine and session factory."""

from collections.abc import AsyncGenerator
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.config import App, DB


def _db_url_with_cache_disabled(url: str) -> str:
    # Some poolers (e.g. Supabase's transaction pooler on port 6543) rotate the
    # underlying connection per transaction; disable the prepared-statement cache
    # so asyncpg never reuses a prepared statement across rotated connections.
    if "prepared_statement_cache_size" in url:
        return url
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}prepared_statement_cache_size=0"


engine = create_async_engine(
    _db_url_with_cache_disabled(DB.database_url),
    echo=App.environment == "development",
    pool_size=5,
    max_overflow=5,
    pool_pre_ping=True,
    connect_args={
        "statement_cache_size": 0,
        "prepared_statement_name_func": lambda: f"__asyncpg_{uuid4().hex}__",
    },
)

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: one transaction per request, commit on success."""
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
