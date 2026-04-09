from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from pydantic import ValidationError

from src.application.auth.dto.user_dto import LoginDTO
from src.application.auth.exceptions import InvalidCredentialsError, UserNotFoundError
from src.application.auth.use_cases.authenticate_user import AuthenticateUserUseCase
from src.application.common.interfaces.jwt_service_interface import IJWTService
from src.application.common.interfaces.password_service import IPasswordService
from src.application.common.interfaces.unit_of_work import IUnitOfWork
from src.domain.auth.entities.user import User


@pytest.fixture
def user() -> User:
    return User(
        id=uuid4(),
        email="test@example.com",
        hashed_password="hashed_ps",
        full_name="Test User",
        is_active=True,
    )


@pytest.fixture
def mock_uow() -> MagicMock:
    uow = MagicMock(spec=IUnitOfWork)
    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=False)
    uow.user_repo.get_by_email = AsyncMock(return_value=None)
    return uow


@pytest.fixture
def mock_password_service() -> MagicMock:
    pass_service = MagicMock(spec=IPasswordService)
    pass_service.verify_password = MagicMock(return_value=True)
    return pass_service


@pytest.fixture
def mock_jwt_service() -> MagicMock:
    jwt_service = MagicMock(spec=IJWTService)
    jwt_service.create_access_token = MagicMock(return_value="access_token")
    return jwt_service


@pytest.fixture
def use_case(
    mock_uow: MagicMock, mock_password_service: MagicMock, mock_jwt_service: MagicMock
) -> AuthenticateUserUseCase:
    return AuthenticateUserUseCase(
        uow=mock_uow,
        password_service=mock_password_service,
        jwt_service=mock_jwt_service,
    )


async def test_authenticate_user_succses(
    use_case: AuthenticateUserUseCase,
    mock_uow: MagicMock,
    user: User,
    mock_jwt_service: MagicMock,
    mock_password_service: MagicMock,
) -> None:
    mock_uow.user_repo.get_by_email = AsyncMock(return_value=user)
    dto = LoginDTO(email=user.email, password="Password1!")
    result = await use_case.execute(dto)
    assert result.access_token != ""
    assert result.user.email == user.email
    mock_password_service.verify_password.assert_called_with(dto.password, user.hashed_password)
    mock_jwt_service.create_access_token.assert_called_once()


async def test_authenticate_user_not_found(
    use_case: AuthenticateUserUseCase, user: User, mock_password_service: MagicMock
) -> None:
    dto = LoginDTO(email=user.email, password="Password1!")
    with pytest.raises(UserNotFoundError):
        await use_case.execute(dto)
    assert mock_password_service.verify_password.call_count == 0


async def test_authenticate_user_password_uncorrect(
    use_case: AuthenticateUserUseCase,
    mock_password_service: MagicMock,
    mock_jwt_service: MagicMock,
    user: MagicMock,
    mock_uow: MagicMock,
) -> None:
    dto = LoginDTO(email=user.email, password="Password1!")
    mock_uow.user_repo.get_by_email = AsyncMock(return_value=user)
    mock_password_service.verify_password.return_value = False
    with pytest.raises(InvalidCredentialsError):
        await use_case.execute(dto)
    assert mock_jwt_service.create_access_token.call_count == 0


def test_authenticate_user_login_dto_uncorrect_email() -> None:
    with pytest.raises(ValidationError):
        LoginDTO(email="not-an-email", password="Password1!")
