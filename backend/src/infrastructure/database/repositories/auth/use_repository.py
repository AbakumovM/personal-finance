from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.auth.entities.user import User
from src.domain.auth.repositories.user_repository import UserRepository
from src.infrastructure.database.models.auth.user import UserModel


class SQLUserRepository(UserRepository):
    """SQLAlchemy реализация UserRepository с маппингом Model ↔ Entity"""

    def __init__(self, session: AsyncSession):
        """
        Инициализация репозитория

        Args:
            session: AsyncSession для работы с БД
        """
        self.session = session

    def _model_to_entity(self, model: UserModel) -> User:
        """Маппинг UserModel → User Entity"""
        return User(
            id=model.id,
            email=model.email,
            hashed_password=model.hashed_password,
            full_name=model.full_name,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def _entity_to_model(self, entity: User) -> UserModel:
        """Маппинг User Entity → UserModel"""
        return UserModel(
            id=entity.id,
            email=entity.email,
            hashed_password=entity.hashed_password,
            full_name=entity.full_name,
            is_active=entity.is_active,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    async def get_by_id(self, user_id: UUID) -> User | None:
        """Получить пользователя по его id"""
        query = select(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(query)
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None

    async def get_by_email(self, email: str) -> User | None:
        """Получить пользователя по его email"""
        query = select(UserModel).where(UserModel.email == email)
        result = await self.session.execute(query)
        model = result.scalar_one_or_none()
        return self._model_to_entity(model) if model else None

    async def create(self, user: User) -> User:
        """Создать нового пользователя"""
        model = self._entity_to_model(user)
        self.session.add(model)
        await self.session.flush()
        await self.session.refresh(model)
        return self._model_to_entity(model)

    async def update(self, user: User) -> User:
        """Обновить данные пользователя"""
        # Получаем существующую модель из БД
        query = select(UserModel).where(UserModel.id == user.id)
        result = await self.session.execute(query)
        model = result.scalar_one_or_none()

        if not model:
            raise ValueError(f"User with id {user.id} not found")

        # Обновляем поля
        model.email = user.email
        model.hashed_password = user.hashed_password
        model.full_name = user.full_name
        model.is_active = user.is_active
        model.updated_at = user.updated_at

        await self.session.flush()
        return self._model_to_entity(model)

    async def delete(self, user_id: UUID) -> None:
        """Удалить пользователя"""
        query = select(UserModel).where(UserModel.id == user_id)
        result = await self.session.execute(query)
        model = result.scalar_one_or_none()

        if model:
            await self.session.delete(model)
            await self.session.flush()
