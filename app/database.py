"""
database.py
-----------
Async SQLAlchemy 2.0 engine + session factory.

Supports two modes:
  • SQLite (default / local dev) — zero install, file-based
  • PostgreSQL (production)      — asyncpg, set DATABASE_URL in .env

The mode is chosen automatically from the DATABASE_URL prefix.
"""

import logging
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

logger = logging.getLogger(__name__)

# ---- Engine ---------------------------------------------------------------

_is_sqlite = settings.database_url.startswith("sqlite")

_connect_args = {"check_same_thread": False, "timeout": 15.0} if _is_sqlite else {}

engine = create_async_engine(
    settings.database_url,
    echo=False,  # Force False to prevent logging emojis that crash Windows Console
    connect_args=_connect_args,
)

logger.info(
    "Database engine created — driver: %s",
    "sqlite+aiosqlite" if _is_sqlite else "postgresql+asyncpg",
)

# ---- Session factory ------------------------------------------------------

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=True,
    autocommit=False,
)

# ---- Base -----------------------------------------------------------------


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""
    pass


# ---- FastAPI dependency ---------------------------------------------------


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
