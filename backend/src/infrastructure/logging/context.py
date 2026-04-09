"""
Утилиты для работы с контекстом логирования.
Позволяют добавлять метаданные в логи из любого места приложения.
"""

from collections.abc import Any, Iterator
from contextlib import contextmanager

import structlog


def set_user_context(user_id: int, email: str) -> None:
    """
    Установить контекст пользователя.
    Используется после успешной аутентификации.
    """
    structlog.contextvars.bind_contextvars(
        user_id=user_id,
        user_email=email,
    )


def set_transaction_context(
    transaction_id: int,
    account_id: int,
    amount: float,
    currency: str,
) -> None:
    """
    Установить контекст транзакции.
    Используется при обработке финансовых операций.
    """
    structlog.contextvars.bind_contextvars(
        transaction_id=transaction_id,
        account_id=account_id,
        amount=amount,
        currency=currency,
    )


@contextmanager
def log_context(**kwargs: Any) -> Iterator[None]:
    """
    Контекстный менеджер для временного добавления контекста в логи.

    Пример:
        with log_context(operation="transfer", from_account=1, to_account=2):
            # Логи внутри этого блока будут содержать дополнительный контекст
            logger.info("processing transfer")
    """
    structlog.contextvars.bind_contextvars(**kwargs)
    try:
        yield
    finally:
        keys = list(kwargs.keys())
        structlog.contextvars.unbind_contextvars(*keys)


def get_current_context() -> dict:
    """Получить текущий контекст логирования"""
    return structlog.contextvars.get_contextvars()
