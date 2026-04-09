from datetime import UTC, datetime, timedelta
from uuid import UUID

from jose import ExpiredSignatureError, JWTError, jwt

from src.application.common.interfaces.jwt_service_interface import IJWTService
from src.infrastructure.config.settings import app_configs
from src.infrastructure.exceptions.jwt_exceptions import InvalidTokenError, TokenExpiredError


class JWTService(IJWTService):
    """Сервис по работе с jwt токенами"""

    def create_access_token(self, user_id: UUID) -> str:
        """
        Создать JWT токен

        Args:
            user_id: UUID пользователя

        Returns:
            str: JWT токен
        """

        expires_delta = timedelta(minutes=app_configs.jwt.access_token_expire_minutes)

        to_encode = {
            "sub": str(user_id),
            "exp": datetime.now(UTC) + expires_delta,
            "type": "access",
        }

        encoded_jwt = jwt.encode(
            to_encode, app_configs.jwt.secret_key, algorithm=app_configs.jwt.algorithm
        )

        return encoded_jwt

    def verify_token(self, token: str) -> UUID:
        """
        Проверить JWT токен

        Args:
            token: JWT строка

        Returns:
            UUID пользователя, если токен валиден, иначе TokenExpiredError, InvalidTokenError
        """

        try:
            payload = jwt.decode(
                token,
                app_configs.jwt.secret_key,
                algorithms=[app_configs.jwt.algorithm],
                options={"require": ["sub", "exp", "type"]},
            )
            if payload.get("type") != "access":
                raise InvalidTokenError("неверный тип токена")

            sub = payload.get("sub")
            if not sub:
                raise InvalidTokenError("отсутствует sub в токене")

            return UUID(payload["sub"])
        except ExpiredSignatureError as e:
            raise TokenExpiredError("Токен истёк") from e
        except JWTError as e:
            raise InvalidTokenError(f"Ошибка токена: {str(e)}") from e
