from fastapi import APIRouter, Depends, status

from src.application.auth.dto.user_dto import CreateUserDTO, LoginDTO
from src.application.auth.use_cases.authenticate_user import AuthenticateUserUseCase
from src.application.auth.use_cases.create_user import CreateUserUseCase
from src.presentation.api.v1.dependencies.auth_dependencies import (
    get_authenticate_user_use_case,
    get_create_user_use_case,
    get_current_user,
)
from src.presentation.schemas.auth.user import AuthResponse, UserCreate, UserLogin, UserResponse

router = APIRouter(prefix="/auth")


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user: UserCreate, use_case: CreateUserUseCase = Depends(get_create_user_use_case)
) -> UserResponse:
    dto = CreateUserDTO(**user.model_dump())
    result = await use_case.execute(dto)
    return UserResponse.model_validate(result.model_dump())


@router.post(
    "/login",
    response_model=AuthResponse,
)
async def login(
    user: UserLogin, use_case: AuthenticateUserUseCase = Depends(get_authenticate_user_use_case)
) -> AuthResponse:
    dto = LoginDTO(**user.model_dump())
    result = await use_case.execute(dto)
    return AuthResponse(access_token=result.access_token, token_type=result.token_type)


@router.get("/me", response_model=UserResponse)
async def get_me(user=Depends(get_current_user)) -> UserResponse:
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )
