from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.accounts.entities.account import Account
from src.domain.accounts.repositories.account_repository import AccountRepository
from src.domain.accounts.value_objects.account_type import AccountType
from src.domain.accounts.value_objects.currency import Currency
from src.infrastructure.database.models.accounts.account import AccountModel


class SQLAccountRepository(AccountRepository):

    def __init__(self, session: AsyncSession):
        self.session = session

    def _model_to_entity(self, model: AccountModel) -> Account:
        return Account(
            id=model.id,
            user_id=model.user_id,
            name=model.name,
            account_type=AccountType(model.account_type),
            currency=Currency(model.currency),
            balance=model.balance,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def _entity_to_model(self, entity: Account) -> AccountModel:
        return AccountModel(
            id=entity.id,
            user_id=entity.user_id,
            name=entity.name,
            account_type=entity.account_type.value,
            currency=entity.currency.value,
            balance=entity.balance,
            is_active=entity.is_active,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    async def get_by_id(self, account_id: UUID) -> Account | None:
        query = select(AccountModel).where(AccountModel.id == account_id)
        result = await self.session.execute(query)
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None

    async def get_by_user_id(self, user_id: UUID) -> list[Account]:
        query = select(AccountModel).where(AccountModel.user_id == user_id)
        result = await self.session.execute(query)
        list_accounts = result.scalars().all()
        return [self._model_to_entity(account) for account in list_accounts]

    async def create(self, account: Account) -> Account:
        model = self._entity_to_model(account)
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return self._model_to_entity(model)

    async def update(self, account: Account) -> Account:
        query = select(AccountModel).where(AccountModel.id == account.id)
        result = await self.session.execute(query)
        model = result.scalar_one_or_none()

        if not model:
            raise ValueError(f"Account with id {account.id} not found")

        model.name = account.name
        model.account_type = account.account_type.value
        model.currency = account.currency.value
        model.balance = account.balance
        model.is_active = account.is_active
        model.updated_at = account.updated_at

        await self.session.flush()
        return self._model_to_entity(model)

    async def delete(self, account_id: UUID) -> None:
        query = select(AccountModel).where(AccountModel.id == account_id)
        result = await self.session.execute(query)
        model = result.scalar_one_or_none()

        if not model:
            raise ValueError(f"Account with id {account_id} not found")

        await self.session.delete(model)
        await self.session.flush()
