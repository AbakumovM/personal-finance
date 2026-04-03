"""
Middleware для добавления контекста в логи (request_id, user_id).
Критично для аудита операций (Задача 10.3 из ROADMAP).
"""

import time
import uuid
from collections.abc import Awaitable, Callable

import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from src.infrastructure.logging.config import bind_context, clear_context, unbind_context


class LoggingContextMiddleware(BaseHTTPMiddleware):
    """
    Добавляет контекст в логи для каждого запроса:
    - request_id: уникальный идентификатор запроса
    - user_id: ID авторизованного пользователя (если есть)
    - client_ip: IP клиента
    - method, path: HTTP метод и путь
    """

    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        # Генерация уникального ID запроса
        request_id = str(uuid.uuid4())

        # Получение данных клиента
        client_ip = request.client.host if request.client else "unknown"
        method = request.method
        path = request.url.path

        # Установка контекста для текущего запроса
        bind_context(
            request_id=request_id,
            client_ip=client_ip,
            method=method,
            path=path,
        )

        # Логгер для текущего запроса
        logger = structlog.get_logger("request")

        # Логирование начала запроса
        logger.info(
            "request.start",
            request_id=request_id,
            client_ip=client_ip,
            method=method,
            path=path,
            query_params=dict(request.query_params),
        )

        # Замер времени выполнения
        start_time = time.time()

        try:
            # Обработка запроса
            response = await call_next(request)

            # Расчет времени выполнения
            duration = (time.time() - start_time) * 1000  # в миллисекундах

            # Логирование успешного завершения запроса
            logger.info(
                "request.complete",
                request_id=request_id,
                status_code=response.status_code,
                duration_ms=round(duration, 2),
                headers=dict(response.headers),
            )

            return response

        except Exception as e:
            # Расчет времени выполнения
            duration = (time.time() - start_time) * 1000

            # Логирование ошибки
            logger.exception(
                "request.error",
                request_id=request_id,
                error_type=type(e).__name__,
                error_message=str(e),
                duration_ms=round(duration, 2),
            )
            raise

        finally:
            # Очистка контекста после запроса
            clear_context()


class AuthContextMiddleware(BaseHTTPMiddleware):
    """
    Middleware для добавления контекста авторизации (user_id).
    Должен быть после аутентификации.
    """

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        # Попытка извлечь user_id из состояния запроса (после аутентификации)
        user_id = None
        if hasattr(request.state, "user_id"):
            user_id = request.state.user_id

        if user_id:
            bind_context(user_id=user_id)

        try:
            return await call_next(request)
        finally:
            if user_id:
                unbind_context("user_id")
