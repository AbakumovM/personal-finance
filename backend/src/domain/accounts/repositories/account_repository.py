from abc import ABC, abstractmethod
from uuid import UUID

from src.domain.accounts.entities.account import Account


class AccountRepository(ABC):
    @abstractmethod
    async def get_by_id(self, account_id: UUID) -> Account | None:
        """Получить аккаунт по его id"""
        ...

    @abstractmethod
    async def get_by_user_id(self, user_id: UUID) -> list[Account]:
        """Получить список всех аккаунтов по user_id"""
        ...

    @abstractmethod
    async def create(self, account: Account) -> Account:
        """Создать аккаунт"""
        ...

    @abstractmethod
    async def update(self, account: Account) -> Account:
        """Обновить аккаунт"""
        ...

    @abstractmethod
    async def delete(self, account_id: UUID) -> None:
        """Удалить аккаунт по его id"""
        ...
