from src.application.auth.dto.auth_response_dto import AuthResponseDTO
from src.application.auth.dto.user_dto import LoginDTO, UserDTO
from src.application.auth.exceptions import InvalidCredentialsError, UserNotFoundError
from src.application.common.interfaces.jwt_service_interface import IJWTService
from src.application.common.interfaces.password_service import IPasswordService
from src.application.common.interfaces.unit_of_work import IUnitOfWork


class AuthenticateUserUseCase:

    def __init__(
        self,
        uow: IUnitOfWork,
        password_service: IPasswordService,
        jwt_service: IJWTService,
    ):
        self.uow = uow
        self.password_service = password_service
        self.jwt_service = jwt_service

    async def execute(self, dto: LoginDTO) -> AuthResponseDTO:
        async with self.uow:
            user = await self.uow.user_repo.get_by_email(dto.email)

        if not user:
            raise UserNotFoundError(f"Пользователь с email {dto.email} не найден")

        is_valid_password = self.password_service.verify_password(
            dto.password, user.hashed_password
        )

        if not is_valid_password:
            raise InvalidCredentialsError("Неверный email или пароль")

        access_token = self.jwt_service.create_access_token(user.id)

        return AuthResponseDTO(
            access_token=access_token,
            user=UserDTO(
                id=user.id,
                email=user.email,
                full_name=user.full_name,
                is_active=user.is_active,
                created_at=user.created_at,
                updated_at=user.updated_at,
            ),
        )
