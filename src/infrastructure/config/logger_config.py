from enum import StrEnum

from pydantic import Field

from src.infrastructure.config.app_config import BaseAppSettings


class LogLevel(StrEnum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class LoggerSettings(BaseAppSettings):

    log_level: str = Field(default=LogLevel.INFO, description="уровень логгирования")
    log_format: str = Field(
        default="text",
        pattern="^(text|json|concise)$",
        description="Формат логов (text, json, concise)",
    )

    log_json: bool = Field(
        default=False, description="Использовать JSON формат для логов (для продакшена)"
    )

    log_to_file: bool = Field(default=False, description="Сохранять логи в файл")

    log_file_path: str = Field(default="logs/app.log", description="Путь к файлу логов")
