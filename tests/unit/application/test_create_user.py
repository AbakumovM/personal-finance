from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from pydantic import ValidationError

from src.application.auth.dto.user_dto import CreateUserDTO
from src.application.auth.exceptions import UserAlreadyExistsError
from src.application.auth.use_cases.create_user import CreateUserUseCase
from src.application.common.interfaces.password_service import IPasswordService
from src.application.common.interfaces.unit_of_work import IUnitOfWork
from src.domain.auth.entities.user import User


@pytest.fixture
def mock_uow() -> MagicMock:
    uow = MagicMock(spec=IUnitOfWork)
    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=False)
    uow.user_repo.get_by_email = AsyncMock(return_value=None)
    uow.user_repo.create = AsyncMock(side_effect=lambda user: user)
    uow.commit = AsyncMock()
    return uow


@pytest.fixture
def mock_password_service() -> MagicMock:
    service = MagicMock(spec=IPasswordService)
    service.hash_password = MagicMock(return_value="hashed_pw")
    return service


@pytest.fixture
def use_case(mock_uow: MagicMock, mock_password_service: MagicMock) -> CreateUserUseCase:
    return CreateUserUseCase(uow=mock_uow, password_service=mock_password_service)


async def test_create_user_returns_dto(
    use_case: CreateUserUseCase, mock_uow: MagicMock, mock_password_service: MagicMock
) -> None:
    dto = CreateUserDTO(
        email="user@example.com", password="Password1!", full_name="Mikhail Abakumov"
    )
    result = await use_case.execute(dto)
    assert result.email == "user@example.com"
    assert result.full_name == "Mikhail Abakumov"
    mock_uow.user_repo.create.assert_called_once()
    mock_password_service.hash_password.assert_called_with("Password1!")


async def test_create_user_raises_if_email_exists(
    use_case: CreateUserUseCase, mock_uow: MagicMock
) -> None:
    mock_uow.user_repo.get_by_email.return_value = User(
        id=uuid4(),
        email="user@example.com",
        hashed_password="Password1!",
        full_name="Mikhail Abakumov",
        is_active=True,
    )
    dto = CreateUserDTO(
        email="user@example.com", password="Password1!", full_name="Mikhail Abakumov"
    )
    with pytest.raises(UserAlreadyExistsError):
        await use_case.execute(dto)
    assert mock_uow.user_repo.create.call_count == 0


def test_create_user_dto_password_is_small() -> None:
    with pytest.raises(ValidationError):
        CreateUserDTO(email="user@example.com", password="Passw", full_name="Mikhail Abakumov")


def test_create_user_dto_password_requires_uppercase_letter() -> None:
    with pytest.raises(ValidationError):
        CreateUserDTO(email="user@example.com", password="password1!", full_name="Mikhail Abakumov")


def test_create_user_dto_password_without_digit_fails() -> None:
    with pytest.raises(ValidationError):
        CreateUserDTO(email="user@example.com", password="Passwordd!", full_name="Mikhail Abakumov")


def test_create_user_dto_password_without_special_char_fails() -> None:
    with pytest.raises(ValidationError):
        CreateUserDTO(email="user@example.com", password="Password12", full_name="Mikhail Abakumov")


def test_create_user_dto_full_name_too_short_fails() -> None:
    with pytest.raises(ValidationError):
        CreateUserDTO(email="user@example.com", password="Password1!", full_name="M")


def test_create_user_dto_invalid_email_fails() -> None:
    with pytest.raises(ValidationError):
        CreateUserDTO(email="user", password="Password1!", full_name="Mikhail Abakumov")
