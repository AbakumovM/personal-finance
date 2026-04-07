from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.application.accounts.dto.account_dto import AccountDTO, CreateAccountDTO, UpdateAccountDTO
from src.application.accounts.exceptions import AccountAccessDeniedError
from src.application.accounts.use_cases.account_use_cases import (
    CreateAccountUseCase,
    DeleteAccountUseCase,
    GetAccountUseCase,
    GetUserAccountsUseCase,
    UpdateAccountUseCase,
)
from src.application.common.interfaces.unit_of_work import IUnitOfWork
from src.domain.accounts.entities.account import Account
from src.domain.accounts.exceptions.account_exceptions import AccountNotFoundError
from src.domain.accounts.value_objects.account_type import AccountType
from src.domain.accounts.value_objects.currency import Currency


@pytest.fixture
def account() -> Account:
    return Account(
        id=uuid4(),
        user_id=uuid4(),
        name="Account Test",
        account_type=AccountType.CASH,
        currency=Currency.RUB,
        balance=Decimal("0"),
        is_active=True,
    )


@pytest.fixture
def mock_uow() -> MagicMock:
    uow = MagicMock(spec=IUnitOfWork)
    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=False)
    uow.account_repo.get_by_id = AsyncMock(return_value=None)
    uow.account_repo.get_by_user_id = AsyncMock(return_value=[])
    uow.account_repo.create = AsyncMock(return_value=None)
    uow.account_repo.update = AsyncMock(return_value=None)
    uow.account_repo.delete = AsyncMock(return_value=None)
    uow.commit = AsyncMock()
    return uow


@pytest.fixture
def create_use_case(mock_uow: MagicMock) -> CreateAccountUseCase:
    return CreateAccountUseCase(uow=mock_uow)


@pytest.fixture
def get_account_use_case(mock_uow: MagicMock) -> GetAccountUseCase:
    return GetAccountUseCase(uow=mock_uow)


@pytest.fixture
def get_user_accounts_use_case(mock_uow: MagicMock) -> GetUserAccountsUseCase:
    return GetUserAccountsUseCase(uow=mock_uow)


@pytest.fixture
def update_account_use_case(mock_uow: MagicMock) -> UpdateAccountUseCase:
    return UpdateAccountUseCase(uow=mock_uow)


@pytest.fixture
def delete_account_use_case(mock_uow: MagicMock) -> DeleteAccountUseCase:
    return DeleteAccountUseCase(uow=mock_uow)


async def test_create_account_use_case(
    create_use_case: CreateAccountUseCase, mock_uow: MagicMock, account: Account
) -> None:
    dto = CreateAccountDTO(
        name=account.name, account_type=account.account_type, currency=account.currency
    )
    user_id = uuid4()
    mock_uow.account_repo.create.return_value = account
    result = await create_use_case.execute(user_id, dto)
    assert result.name == dto.name
    assert result.account_type == dto.account_type
    assert result.currency == dto.currency
    mock_uow.commit.assert_called_once()


async def test_get_account_succses_returns_dto(
    get_account_use_case: GetAccountUseCase, mock_uow: MagicMock, account: Account
) -> None:
    mock_uow.account_repo.get_by_id.return_value = account
    user_id = account.user_id

    result = await get_account_use_case.execute(user_id=user_id, account_id=account.id)
    assert result.id == account.id
    assert result.user_id == user_id
    assert isinstance(result, AccountDTO)


async def test_get_account_not_found(get_account_use_case: GetAccountUseCase) -> None:
    with pytest.raises(AccountNotFoundError):
        await get_account_use_case.execute(user_id=uuid4(), account_id=uuid4())


async def test_get_account_access_denied(
    get_account_use_case: GetAccountUseCase, mock_uow: MagicMock, account: Account
) -> None:
    mock_uow.account_repo.get_by_id.return_value = account
    user_id = uuid4()
    with pytest.raises(AccountAccessDeniedError):
        await get_account_use_case.execute(user_id=user_id, account_id=account.id)


async def test_get_user_accounts_returns_list(
    get_user_accounts_use_case: GetUserAccountsUseCase, mock_uow: MagicMock, account: Account
) -> None:
    mock_uow.account_repo.get_by_user_id.return_value = [account]

    result = await get_user_accounts_use_case.execute(account.user_id)
    assert isinstance(result, list)
    assert len(result) > 0


async def test_get_user_accounts_returns_list_null(
    get_user_accounts_use_case: GetUserAccountsUseCase, mock_uow: MagicMock
) -> None:
    mock_uow.account_repo.get_by_user_id.return_value = []
    result = await get_user_accounts_use_case.execute(uuid4())
    assert isinstance(result, list)
    assert len(result) == 0


async def test_update_account_name_succsess(
    update_account_use_case: UpdateAccountUseCase, mock_uow: MagicMock, account: Account
) -> None:
    mock_uow.account_repo.get_by_id.return_value = account
    dto = UpdateAccountDTO(name="new test name")
    update_account = account
    update_account.name = dto.name
    mock_uow.account_repo.update.return_value = update_account
    result = await update_account_use_case.execute(
        user_id=account.user_id, account_id=account.id, dto=dto
    )
    assert result.name == dto.name
    assert result.is_active == account.is_active
    mock_uow.commit.assert_called_once()


async def test_update_account_is_active_succsess(
    update_account_use_case: UpdateAccountUseCase, mock_uow: MagicMock, account: Account
) -> None:
    mock_uow.account_repo.get_by_id.return_value = account
    dto = UpdateAccountDTO(is_active=False)
    update_account = account
    update_account.is_active = dto.is_active
    mock_uow.account_repo.update.return_value = update_account
    result = await update_account_use_case.execute(
        user_id=account.user_id, account_id=account.id, dto=dto
    )
    assert result.is_active == dto.is_active
    mock_uow.commit.assert_called_once()


async def test_update_account_is_active_name_succsess(
    update_account_use_case: UpdateAccountUseCase, mock_uow: MagicMock, account: Account
) -> None:
    mock_uow.account_repo.get_by_id.return_value = account
    dto = UpdateAccountDTO(name="new test name", is_active=False)
    update_account = account
    update_account.name = dto.name
    update_account.is_active = dto.is_active
    mock_uow.account_repo.update.return_value = update_account
    result = await update_account_use_case.execute(
        user_id=account.user_id, account_id=account.id, dto=dto
    )
    assert result.is_active == dto.is_active
    assert result.name == dto.name
    mock_uow.commit.assert_called_once()


async def test_update_account_raise_not_found(
    update_account_use_case: UpdateAccountUseCase, mock_uow: MagicMock, account: Account
) -> None:
    dto = UpdateAccountDTO(name="new test name", is_active=False)
    user_id = uuid4()
    account_id = uuid4()
    with pytest.raises(AccountNotFoundError):
        await update_account_use_case.execute(user_id, account_id, dto)


async def test_update_account_raise_access_denied(
    update_account_use_case: UpdateAccountUseCase, mock_uow: MagicMock, account: Account
) -> None:
    mock_uow.account_repo.get_by_id.return_value = account
    dto = UpdateAccountDTO(name="new test name", is_active=False)
    user_id = uuid4()
    with pytest.raises(AccountAccessDeniedError):
        await update_account_use_case.execute(user_id, account.id, dto)


async def test_delete_account_succsess(
    delete_account_use_case: DeleteAccountUseCase, mock_uow: MagicMock, account: Account
) -> None:
    mock_uow.account_repo.get_by_id.return_value = account
    await delete_account_use_case.execute(account.user_id, account.id)
    mock_uow.commit.assert_called_once()


async def test_delete_account_not_found(
    delete_account_use_case: DeleteAccountUseCase, mock_uow: MagicMock, account: Account
) -> None:

    user_id = uuid4()
    account_id = uuid4()
    with pytest.raises(AccountNotFoundError):
        await delete_account_use_case.execute(user_id, account_id)


async def test_delete_account_access_denied(
    delete_account_use_case: DeleteAccountUseCase, mock_uow: MagicMock, account: Account
) -> None:
    mock_uow.account_repo.get_by_id.return_value = account
    user_id = uuid4()
    with pytest.raises(AccountAccessDeniedError):
        await delete_account_use_case.execute(user_id, account.id)
