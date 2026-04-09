from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

from src.application.auth.use_cases.authenticate_user import AuthenticateUserUseCase
from src.application.auth.use_cases.create_user import CreateUserUseCase
from src.application.common.interfaces.jwt_service_interface import IJWTService
from src.application.common.interfaces.unit_of_work import IUnitOfWork
from src.domain.auth.entities.user import User
from src.infrastructure.database.session import AsyncSessionLocal
from src.infrastructure.database.unit_of_work import SQLAlchemyUnitOfWork
from src.infrastructure.exceptions.jwt_exceptions import InvalidTokenError, TokenExpiredError
from src.infrastructure.services.jwt_service import JWTService
from src.infrastructure.services.password_service import PasswordService

api_key_scheme = APIKeyHeader(name="Authorization")


def get_uow() -> IUnitOfWork:
    return SQLAlchemyUnitOfWork(AsyncSessionLocal)


def get_password_service() -> PasswordService:
    return PasswordService()


def get_jwt_service() -> IJWTService:
    return JWTService()


def get_create_user_use_case(
    uow: IUnitOfWork = Depends(get_uow),
    password_service: PasswordService = Depends(get_password_service),
) -> CreateUserUseCase:
    return CreateUserUseCase(uow, password_service)


def get_authenticate_user_use_case(
    uow: IUnitOfWork = Depends(get_uow),
    password_service: PasswordService = Depends(get_password_service),
    jwt_service: IJWTService = Depends(get_jwt_service),
) -> AuthenticateUserUseCase:
    return AuthenticateUserUseCase(uow, password_service, jwt_service)


async def get_current_user(
    token: str = Depends(api_key_scheme),
    jwt_service: IJWTService = Depends(get_jwt_service),
    uow: IUnitOfWork = Depends(get_uow),
) -> User:
    try:
        user_id = jwt_service.verify_token(token)
    except (TokenExpiredError, InvalidTokenError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        ) from None
    async with uow:
        user = await uow.user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        ) from None
    return user
