class InvalidTokenError(Exception):
    """Некорректный токен"""

    ...


class TokenExpiredError(Exception):
    """Закончился цикл жизни токена"""

    ...
