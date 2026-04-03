class DomainError(Exception):
    pass


class UserAlreadyExistsError(DomainError):
    """Ошибка, когда пользователь уже есть в базе"""

    pass


class InvalidCredentialsError(DomainError):
    """Ошибка в передаваемых данных для регистрации"""

    pass


class UserNotFoundError(DomainError):
    """Пользователь не найден"""

    pass
