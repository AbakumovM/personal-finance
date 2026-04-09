from collections.abc import AsyncGenerator
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from src.infrastructure.database.unit_of_work import SQLAlchemyUnitOfWork
from src.presentation.api.v1.dependencies.auth_dependencies import get_uow
from src.setup.fastapi_setup import create_fastapi_app


@pytest.fixture
async def async_client(engine: AsyncEngine, create_tables: None) -> AsyncGenerator[AsyncClient]:
    app = create_fastapi_app()
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    # переопределяем get_uow — подставляем тестовый движок
    app.dependency_overrides[get_uow] = lambda: SQLAlchemyUnitOfWork(session_factory)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
async def registered_user(async_client: AsyncClient) -> dict:
    payload = {
        "email": f"fixture-{uuid4().hex[:8]}@example.com",
        "password": "Password1!",
        "full_name": "Fixture User",
    }
    response = await async_client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    return {"password": payload["password"], **response.json()}
