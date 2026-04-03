from datetime import datetime
from uuid import uuid4

from src.application.auth.dto.user_dto import CreateUserDTO, UserDTO
from src.application.auth.exceptions import UserAlreadyExistsError
from src.application.common.interfaces.password_service import IPasswordService
from src.application.common.interfaces.unit_of_work import IUnitOfWork
from src.domain.auth.entities.user import User


class CreateUserUseCase:
    def __init__(self, uow: IUnitOfWork, password_service: IPasswordService):
        self.uow = uow
        self.password_service = password_service

    async def execute(self, dto: CreateUserDTO) -> UserDTO:
        async with self.uow as uow:
            user_exist = await uow.user_repo.get_by_email(dto.email)
            if user_exist:
                raise UserAlreadyExistsError(
                    f"Пользователь с email {dto.email} уже есть в системе."
                    " Проверьте корректность email"
                )

            # создаем entity
            user = User(
                id=uuid4(),
                email=dto.email,
                hashed_password=self.password_service.hash_password(dto.password),
                full_name=dto.full_name,
                is_active=True,
                created_at=datetime.now(),
                updated_at=datetime.now(),
            )

            saved_user = await uow.user_repo.create(user)
            await uow.commit()

            return UserDTO(
                id=saved_user.id,
                email=saved_user.email,
                full_name=saved_user.full_name,
                is_active=saved_user.is_active,
                created_at=saved_user.created_at,
                updated_at=saved_user.updated_at,
            )
