from enum import StrEnum

from pydantic import Field
from pydantic_settings import BaseSettings


class BaseAppSettings(BaseSettings):

    local: bool = Field(validation_alias="LOCAL", default=True)
    debug: bool = Field(validation_alias="DEBUG", default=False)


class Environment(StrEnum):
    """Окружение приложения"""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TESTING = "testing"


class AppSettings(BaseAppSettings):

    name: str = Field(
        default="Personal Finance Management Platform", description="Наименование приложения"
    )

    version: str = Field(default="1.0.0", description="Версия приложения.")

    app_host: str = Field(validation_alias="APP_HOST", default="0.0.0.0")

    app_port: int = Field(validation_alias="APP_PORT", default="8080")

    api_prefix: str = Field(default="/api", description="Префикс для всех API эндпоинтов")

    docs_url: str | None = Field(default="/docs", description="URL для Swagger UI")

    openapi_url: str | None = Field(default="/openapi.json", description="URL для OpenAPI схемы")

    environment: Environment = Field(
        default=Environment.DEVELOPMENT, description="Окружение приложения"
    )
