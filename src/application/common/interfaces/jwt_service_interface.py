from abc import ABC, abstractmethod
from uuid import UUID


class IJWTService(ABC):
    "Интерфейс для работы с jwt токеном"

    @abstractmethod
    def create_access_token(self, user_id: UUID) -> str:
        pass

    @abstractmethod
    def verify_token(self, token: str) -> UUID:
        pass
