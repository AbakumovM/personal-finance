import logging
import sys
from pathlib import Path
from typing import Any

import structlog

from src.infrastructure.config.app_config import Environment
from src.infrastructure.config.settings import app_configs


def setup_structlog() -> None:
    """Базовая настройка логгирования для всег оприложения. Используем бибилиотеку structlog."""

    is_prod = app_configs.app.environment == Environment.PRODUCTION

    log_level = getattr(logging, app_configs.logger.log_level, logging.INFO)

    # Процессоры для консоли (разработка)
    console_processors = [
        # Добавление контекста из contextvars
        structlog.contextvars.merge_contextvars,
        # Добавление уровня логирования
        structlog.processors.add_log_level,
        # Добавление временной метки
        structlog.processors.TimeStamper(fmt="iso"),
        # Форматирование исключений
        structlog.processors.format_exc_info,
        # Добавление имени логгера
        structlog.processors.CallsiteParameterAdder(
            parameters=[
                structlog.processors.CallsiteParameter.PATHNAME,  # имя логгера
                structlog.processors.CallsiteParameter.FILENAME,  # имя файла
                structlog.processors.CallsiteParameter.FUNC_NAME,  # имя функции
                structlog.processors.CallsiteParameter.LINENO,  # номер строки
            ]
        ),
        # Рендеринг для консоли (читаемый формат)
        structlog.dev.ConsoleRenderer(
            colors=not is_prod,  # Цвета в консоли, если не продакшен
            exception_formatter=structlog.dev.RichTracebackFormatter(
                show_locals=True,
                max_frames=10,
            ),
        ),
    ]

    # Процессоры для JSON (продакшен)
    json_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.format_exc_info,
        structlog.processors.CallsiteParameterAdder(
            parameters=[
                structlog.processors.CallsiteParameter.PATHNAME,  # имя логгера
                structlog.processors.CallsiteParameter.FILENAME,  # имя файла
                structlog.processors.CallsiteParameter.FUNC_NAME,  # имя функции
                structlog.processors.CallsiteParameter.LINENO,  # номер строки
            ]
        ),
        structlog.processors.dict_tracebacks,
        structlog.processors.JSONRenderer(),
    ]

    processors = json_processors if app_configs.logger.log_json else console_processors

    # Настройка structlog
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        cache_logger_on_first_use=True,
    )

    # Интеграция с стандартной библиотекой logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )

    # Настройка файлового логирования (если включено)
    if app_configs.logger.log_to_file:
        _setup_file_logging(log_level)

    # Логирование факта настройки
    logger = structlog.get_logger("logging.setup")
    logger.info(
        "logging.setup",
        environment=app_configs.app.environment,
        log_level=app_configs.logger.log_level,
        log_json=app_configs.logger.log_json,
        log_to_file=app_configs.logger.log_to_file,
        log_file_path=app_configs.logger.log_file_path if app_configs.logger.log_to_file else None,
    )


def _setup_file_logging(log_level: int) -> None:
    """Настройка файлового логирования"""
    from logging.handlers import RotatingFileHandler

    from pythonjsonlogger import jsonlogger

    # Создание директории для логов
    log_path = Path(app_configs.logger.log_file_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Ротирующий файловый обработчик (10MB, 5 файлов)
    file_handler = RotatingFileHandler(
        filename=app_configs.logger.log_file_path,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(log_level)

    # JSON форматтер для файла
    formatter = jsonlogger.JsonFormatter(
        "%(timestamp)s %(level)s %(name)s %(message)s %(exc_info)s", datefmt="%Y-%m-%dT%H:%M:%S"
    )
    file_handler.setFormatter(formatter)

    # Добавление обработчика к корневому логгеру
    logging.getLogger().addHandler(file_handler)


def get_logger(name: str = __name__) -> structlog.BoundLogger:
    """
    Универсальная функция для получения логгера.
    Используйте везде в проекте вместо logging.getLogger().

    Пример:
        logger = get_logger(__name__)
        logger.info("user.created", user_id=123, email="user@example.com")
    """
    return structlog.get_logger(name)


def bind_context(**kwargs: Any) -> None:
    """
    Привязать контекст к текущему логгеру.
    Полезно для добавления метаданных в логи текущего запроса/операции.

    Пример:
        bind_context(user_id=123, request_id="abc-123")
    """
    structlog.contextvars.bind_contextvars(**kwargs)


def unbind_context(*keys: str) -> None:
    """
    Отвязать контекст по ключам.

    Пример:
        unbind_context("user_id", "request_id")
    """
    structlog.contextvars.unbind_contextvars(*keys)


def clear_context() -> None:
    """Очистить весь контекст"""
    structlog.contextvars.clear_contextvars()
