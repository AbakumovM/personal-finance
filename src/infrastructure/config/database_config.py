from pydantic import Field

from src.infrastructure.config.app_config import BaseAppSettings


class DatabaseSettings(BaseAppSettings):

    username: str = Field(validation_alias="POSTGRES_USER", description="Имя пользователя")
    password: str = Field(validation_alias="POSTGRES_PASSWORD", description="Пароль пользователя")
    host: str = Field(validation_alias="POSTGRES_HOST", description="Хост базы")
    port: int = Field(validation_alias="POSTGRES_PORT", description="Порт")
    database_name: str = Field(validation_alias="POSTGRES_DB", description="Название базы данных")
    database_name_test: str = Field(
        default="finance_db_test",
        validation_alias="POSTGRES_DB_TEST",
        description="название тестовой базы",
    )

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.username}:{self.password}@{self.host}:{self.port}/{self.database_name}"

    @property
    def database_url_sync(self) -> str:
        """URL для Alembic (sync, без asyncpg)."""
        return f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database_name}"

    @property
    def database_url_test(self) -> str:
        return f"postgresql+asyncpg://{self.username}:{self.password}@{self.host}:{self.port}/{self.database_name_test}"
