"""FastAPI dependency injection."""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.database import get_db_session
from src.shared.cache import cache


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get database session dependency."""
    async for session in get_db_session():
        yield session


async def get_cache():
    """Get cache dependency."""
    return cache
