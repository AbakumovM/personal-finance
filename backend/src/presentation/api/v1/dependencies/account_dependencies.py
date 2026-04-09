from fastapi import Depends

from src.application.accounts.use_cases.account_use_cases import (
    CreateAccountUseCase,
    DeleteAccountUseCase,
    GetAccountUseCase,
    GetUserAccountsUseCase,
    UpdateAccountUseCase,
)
from src.application.common.interfaces.unit_of_work import IUnitOfWork
from src.presentation.api.v1.dependencies.auth_dependencies import get_uow


async def get_create_account_use_case(uow: IUnitOfWork = Depends(get_uow)) -> CreateAccountUseCase:
    return CreateAccountUseCase(uow)


async def get_account_use_case(uow: IUnitOfWork = Depends(get_uow)) -> GetAccountUseCase:
    return GetAccountUseCase(uow)


async def get_user_accounts_use_case(uow: IUnitOfWork = Depends(get_uow)) -> GetUserAccountsUseCase:
    return GetUserAccountsUseCase(uow)


async def get_update_account_use_case(uow: IUnitOfWork = Depends(get_uow)) -> UpdateAccountUseCase:
    return UpdateAccountUseCase(uow)


async def get_delete_account_use_case(uow: IUnitOfWork = Depends(get_uow)) -> DeleteAccountUseCase:
    return DeleteAccountUseCase(uow)
