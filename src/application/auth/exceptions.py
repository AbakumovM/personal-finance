class UserAlreadyExistsError(Exception):
    """
    Пользователь уже есть в системе
    """

    ...


class UserNotFoundError(Exception):
    """
    Пользователя не найден
    """

    ...


class InvalidCredentialsError(Exception):
    """
    Пользователь передал неверный пароль
    """
