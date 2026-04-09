from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.application.accounts.exceptions import AccountAccessDeniedError
from src.application.auth.exceptions import (
    InvalidCredentialsError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from src.domain.accounts.exceptions.account_exceptions import AccountNotFoundError
from src.infrastructure.config.settings import app_configs
from src.infrastructure.logging.config import setup_structlog
from src.infrastructure.logging.middleware import LoggingContextMiddleware
from src.presentation.api.v1.routers import auth, health, accounts
from src.setup.lifespan import lifespan


def create_fastapi_app() -> FastAPI:
    # настраиваем логгер
    setup_structlog()

    app = FastAPI(
        title=app_configs.app.name,
        version=app_configs.app.version,
        lifespan=lifespan,
        docs_url=app_configs.app.docs_url,
        openapi_url=app_configs.app.openapi_url,
    )
    app.add_middleware(LoggingContextMiddleware)
    # добавляем мидлваре
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # запросы с любых доменов
        allow_credentials=True,  # разрешение отправки куки
        allow_methods=["*"],  # разрешены все методы
        allow_headers=["*"],  # разрешены любые заголовки
    )

    # роутер
    app.include_router(health.router, prefix="/api/v1", tags=["Health"])
    app.include_router(auth.router, prefix="/api/v1", tags=["Auth"])
    app.include_router(accounts.router, prefix="/api/v1", tags=["Accounts"])

    @app.exception_handler(UserAlreadyExistsError)
    async def user_exists_handler(request: Request, exc: UserAlreadyExistsError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(UserNotFoundError)
    async def user_not_found_handler(request: Request, exc: UserNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(InvalidCredentialsError)
    async def invalid_credentials_handler(
        request: Request, exc: InvalidCredentialsError
    ) -> JSONResponse:
        return JSONResponse(status_code=401, content={"detail": str(exc)})

    @app.exception_handler(AccountNotFoundError)
    async def account_not_found_handler(
        request: Request, exc: AccountNotFoundError
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(AccountAccessDeniedError)
    async def account_access_denied_handler(
        request: Request, exc: AccountAccessDeniedError
    ) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": str(exc)})

    return app
