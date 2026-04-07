from datetime import datetime
from uuid import UUID, uuid4

from src.application.accounts.dto.account_dto import AccountDTO, CreateAccountDTO, UpdateAccountDTO
from src.application.accounts.exceptions import AccountAccessDeniedError
from src.application.common.interfaces.unit_of_work import IUnitOfWork
from src.domain.accounts.entities.account import Account
from src.domain.accounts.exceptions.account_exceptions import AccountNotFoundError


class CreateAccountUseCase:

    def __init__(self, uow: IUnitOfWork):
        self.uow = uow

    async def execute(self, user_id: UUID, dto: CreateAccountDTO) -> AccountDTO:
        async with self.uow as uow:
            account = Account(
                id=uuid4(),
                user_id=user_id,
                name=dto.name,
                account_type=dto.account_type,
                currency=dto.currency,
                balance=dto.balance,
                is_active=True,
                created_at=datetime.now(),
                updated_at=datetime.now(),
            )
            seved_account = await uow.account_repo.create(account)
            await uow.commit()

            return AccountDTO(
                id=seved_account.id,
                user_id=seved_account.user_id,
                name=seved_account.name,
                account_type=seved_account.account_type,
                currency=seved_account.currency,
                balance=seved_account.balance,
                is_active=seved_account.is_active,
                created_at=seved_account.created_at,
                updated_at=seved_account.updated_at,
            )


class GetAccountUseCase:

    def __init__(self, uow: IUnitOfWork):
        self.uow = uow

    async def execute(self, user_id: UUID, account_id: UUID) -> AccountDTO:
        async with self.uow as uow:
            account = await uow.account_repo.get_by_id(account_id=account_id)
            if not account:
                raise AccountNotFoundError("Account not found")

            if account.user_id != user_id:
                raise AccountAccessDeniedError("Access to account is denied")

            return AccountDTO(
                id=account.id,
                user_id=account.user_id,
                name=account.name,
                account_type=account.account_type,
                currency=account.currency,
                balance=account.balance,
                is_active=account.is_active,
                created_at=account.created_at,
                updated_at=account.updated_at,
            )


class GetUserAccountsUseCase:
    def __init__(self, uow: IUnitOfWork):
        self.uow = uow

    async def execute(self, user_id: UUID) -> list[AccountDTO]:
        async with self.uow as uow:
            accounts = await uow.account_repo.get_by_user_id(user_id=user_id)
            return [
                AccountDTO(
                    id=account.id,
                    user_id=account.user_id,
                    name=account.name,
                    account_type=account.account_type,
                    currency=account.currency,
                    balance=account.balance,
                    is_active=account.is_active,
                    created_at=account.created_at,
                    updated_at=account.updated_at,
                )
                for account in accounts
            ]


class UpdateAccountUseCase:

    def __init__(self, uow: IUnitOfWork):
        self.uow = uow

    async def execute(self, user_id: UUID, account_id: UUID, dto: UpdateAccountDTO) -> AccountDTO:
        async with self.uow as uow:
            account = await uow.account_repo.get_by_id(account_id)

            if not account:
                raise AccountNotFoundError("Account not found")

            if account.user_id != user_id:
                raise AccountAccessDeniedError("Access to account is denied")

            if dto.name is not None:
                account.update_name(dto.name)

            if dto.is_active is not None:
                if dto.is_active:
                    account.activate()
                else:
                    account.deactivate()

            update_account = await uow.account_repo.update(account)
            await uow.commit()

            return AccountDTO(
                id=update_account.id,
                user_id=update_account.user_id,
                name=update_account.name,
                account_type=update_account.account_type,
                currency=update_account.currency,
                balance=update_account.balance,
                is_active=update_account.is_active,
                created_at=update_account.created_at,
                updated_at=update_account.updated_at,
            )


class DeleteAccountUseCase:

    def __init__(self, uow: IUnitOfWork):
        self.uow = uow

    async def execute(self, user_id: UUID, account_id: UUID) -> None:
        async with self.uow as uow:
            account = await uow.account_repo.get_by_id(account_id)

            if not account:
                raise AccountNotFoundError("Account not found")

            if account.user_id != user_id:
                raise AccountAccessDeniedError("Access to account is denied")

            await uow.account_repo.delete(account_id)
            await uow.commit()
