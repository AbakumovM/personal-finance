from abc import ABC, abstractmethod
from uuid import UUID

from src.domain.auth.entities.user import User


class UserRepository(ABC):

    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> User | None:
        """Получить пользователя по его id"""
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        """Получить пользовател по его email"""
        pass

    @abstractmethod
    async def create(self, user: User) -> User:
        """Создать нового пользователя"""
        pass

    @abstractmethod
    async def update(self, user: User) -> User:
        """Обновить данные по пользователю"""
        pass

    @abstractmethod
    async def delete(self, user_id: UUID) -> None:
        """Удалить пользовтаеля"""
        pass
