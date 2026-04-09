from pydantic import Field

from src.infrastructure.config.app_config import BaseAppSettings


class RedisSettings(BaseAppSettings):
    """Настройки Redis"""

    redis_db: int = Field(
        validation_alias="REDIS_DB", default=0, description="Номер базы данных Redis"
    )

    redis_host: str = Field(validation_alias="REDIS_HOST", description="Redis хост")

    redis_port: int = Field(validation_alias="REDIS_PORT", description="Redis порт")

    decode_responses: bool = Field(default=True, description="Декодировать ответы в UTF-8")

    socket_connect_timeout: int = Field(
        default=5, ge=1, description="Таймаут подключения (секунды)"
    )

    socket_timeout: int = Field(default=5, ge=1, description="Таймаут операций (секунды)")

    health_check_interval: int = Field(
        default=30, ge=0, description="Интервал проверки здоровья (секунды)"
    )

    max_connections: int = Field(default=50, ge=1, description="Максимальное количество соединений")

    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"
