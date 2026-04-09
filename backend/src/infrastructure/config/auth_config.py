from pydantic import Field

from src.infrastructure.config.app_config import BaseAppSettings


class JWTService(BaseAppSettings):
    secret_key: str = Field(
        validation_alias="SECRET_KEY",
        description="секретный ключ (генерируется один раз, хранится в .env)",
    )
    algorithm: str = Field(validation_alias="ALGORITHM", description=" алгоритм подписи")
    access_token_expire_minutes: int = Field(
        validation_alias="ACCESS_TOKEN_EXPIRE_MINUTES", description="время жизни токена"
    )
