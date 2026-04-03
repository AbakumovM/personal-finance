from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.session import AsyncSessionLocal


async def get_db() -> AsyncGenerator[AsyncSession]:
    """Возвращает сессию БД. Сессия закрывается после ответа."""
    async with AsyncSessionLocal() as session:
        yield session
