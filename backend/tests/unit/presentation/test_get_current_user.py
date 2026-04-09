from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import HTTPException

from src.application.common.interfaces.jwt_service_interface import IJWTService
from src.application.common.interfaces.unit_of_work import IUnitOfWork
from src.domain.auth.entities.user import User
from src.infrastructure.exceptions.jwt_exceptions import InvalidTokenError, TokenExpiredError
from src.presentation.api.v1.dependencies.auth_dependencies import get_current_user


@pytest.fixture
def mock_jwt_service() -> MagicMock:
    jwt_service = MagicMock(spec=IJWTService)
    jwt_service.verify_token = MagicMock(return_value=uuid4())
    return jwt_service


@pytest.fixture
def mock_uow() -> MagicMock:
    uow = MagicMock(spec=IUnitOfWork)
    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=False)
    return uow


async def test_returns_user_for_valid_token(
    mock_jwt_service: MagicMock, mock_uow: MagicMock
) -> None:
    user = User(
        id=uuid4(),
        email="test@email.com",
        hashed_password="password",
        full_name="test name",
        is_active=True,
    )
    mock_jwt_service.verify_token.return_value = user.id
    mock_uow.user_repo.get_by_id = AsyncMock(return_value=user)

    result = await get_current_user(token="token", jwt_service=mock_jwt_service, uow=mock_uow)
    assert isinstance(result, User)
    assert result.email == user.email


async def test_raises_401_for_expired_token(
    mock_jwt_service: MagicMock, mock_uow: MagicMock
) -> None:
    mock_jwt_service.verify_token.side_effect = TokenExpiredError("expired")
    with pytest.raises(HTTPException) as exc_info:
        await get_current_user(token="token", jwt_service=mock_jwt_service, uow=mock_uow)
    assert exc_info.value.status_code == 401


async def test_raises_401_for_invalid_token(
    mock_jwt_service: MagicMock, mock_uow: MagicMock
) -> None:
    mock_jwt_service.verify_token.side_effect = InvalidTokenError("expired")
    with pytest.raises(HTTPException) as exc_info:
        await get_current_user(token="token", jwt_service=mock_jwt_service, uow=mock_uow)
    assert exc_info.value.status_code == 401


async def test_raises_401_for_nonexistent_user(
    mock_jwt_service: MagicMock, mock_uow: MagicMock
) -> None:
    mock_jwt_service.verify_token.return_value = uuid4()
    mock_uow.user_repo.get_by_id = AsyncMock(return_value=None)
    with pytest.raises(HTTPException) as exc_info:
        await get_current_user(token="token", jwt_service=mock_jwt_service, uow=mock_uow)
    assert exc_info.value.status_code == 401
