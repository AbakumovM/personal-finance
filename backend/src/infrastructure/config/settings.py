from pydantic import Field
from pydantic_settings import BaseSettings

from src.infrastructure.config.app_config import AppSettings
from src.infrastructure.config.auth_config import JWTService
from src.infrastructure.config.database_config import DatabaseSettings
from src.infrastructure.config.logger_config import LoggerSettings
from src.infrastructure.config.redis_config import RedisSettings


class Configs(BaseSettings):

    app: AppSettings = Field(default_factory=AppSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    logger: LoggerSettings = Field(default_factory=LoggerSettings)
    jwt: JWTService = Field(default_factory=JWTService)


app_configs = Configs()

__all__ = ["app_configs"]
