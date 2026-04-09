from abc import ABC, abstractmethod
from typing import Self

from src.domain.accounts.repositories.account_repository import AccountRepository
from src.domain.auth.repositories.user_repository import UserRepository


class IUnitOfWork(ABC):
    """
    Контракт Единицы Работы.
    Управляет транзакцией и предоставляет доступ к репозиториям.
    """

    @property
    @abstractmethod
    def user_repo(self) -> UserRepository:
        pass

    @property
    @abstractmethod
    def account_repo(self) -> AccountRepository:
        pass

    @abstractmethod
    async def __aenter__(self) -> Self:
        pass

    @abstractmethod
    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: object
    ) -> None:
        pass

    @abstractmethod
    async def commit(self) -> None:
        pass

    @abstractmethod
    async def rollback(self) -> None:
        pass
