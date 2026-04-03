import asyncio
from collections.abc import Generator

import pytest
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from src.infrastructure.config.settings import app_configs
from src.infrastructure.database.base import Base
from src.infrastructure.database.models.auth.user import UserModel  # noqa: F401


@pytest.fixture(scope="session")
def engine() -> AsyncEngine:
    return create_async_engine(
        app_configs.database.database_url_test, poolclass=NullPool, echo=False
    )


@pytest.fixture(scope="session")
def create_tables(engine: AsyncEngine) -> Generator[None]:  # sync, не async
    async def _setup() -> None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def _teardown() -> None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)

    asyncio.run(_setup())
    yield
    asyncio.run(_teardown())
