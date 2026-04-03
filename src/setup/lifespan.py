import contextlib
from collections.abc import AsyncGenerator

from fastapi import FastAPI

from src.infrastructure.config.settings import app_configs
from src.infrastructure.logging.config import get_logger

logger = get_logger()


async def on_startup() -> None:

    logger.info(
        "app.startup",
        name=app_configs.app.name,
        version=app_configs.app.version,
        environment=app_configs.app.environment,
        debug=app_configs.app.debug,
        host=app_configs.app.app_host,
        port=app_configs.app.app_port,
    )

    logger.info("services.initializing", message="Инициализация сервисов...")

    logger.info("services.ready", message="Все сервисы инициализированы")
    logger.info("app.ready", message="Приложение готово к работе!")


async def on_shutdown() -> None:

    logger.info("app.shutdown", message="Начало остановки приложения")
    logger.info("services.cleaning", message="Очистка ресурсов...")

    logger.info("services.cleaned", message="Все ресурсы освобождены")
    logger.info("app.stopped", message="Приложение остановлено")


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    await on_startup()
    yield
    await on_shutdown()
