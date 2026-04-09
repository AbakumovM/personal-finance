from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.application.common.interfaces.unit_of_work import IUnitOfWork
from src.domain.accounts.repositories.account_repository import AccountRepository
from src.domain.auth.repositories.user_repository import UserRepository
from src.infrastructure.database.repositories.accounts.account_repository import (
    SQLAccountRepository,
)
from src.infrastructure.database.repositories.auth.use_repository import SQLUserRepository


class SQLAlchemyUnitOfWork(IUnitOfWork):

    def __init__(self, session_factory: async_sessionmaker):
        self._session_factory = session_factory
        self._session: AsyncSession | None = None

    @property
    def user_repo(self) -> UserRepository:
        return SQLUserRepository(self._session)

    @property
    def account_repo(self) -> AccountRepository:
        return SQLAccountRepository(self._session)

    async def __aenter__(self) -> "IUnitOfWork":
        self._session = self._session_factory()
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: object
    ) -> None:
        try:
            if exc_type is not None:
                await self.rollback()
        finally:
            if self._session is not None:
                await self._session.close()
                self._session = None

    async def commit(self) -> None:
        assert self._session is not None
        await self._session.commit()

    async def rollback(self) -> None:
        assert self._session is not None
        await self._session.rollback()
