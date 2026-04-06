from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from src.domain.accounts.exceptions.account_exceptions import InsufficientFundsError
from src.domain.accounts.value_objects.account_type import AccountType
from src.domain.accounts.value_objects.currency import Currency


@dataclass()
class Account:
    id: UUID
    user_id: UUID
    name: str
    account_type: AccountType
    currency: Currency
    balance: Decimal
    is_active: bool
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def deposit(self, amount: Decimal) -> None:
        """Пополнить баланс счета"""
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self.balance += amount
        self.updated_at = datetime.now()

    def withdraw(self, amount: Decimal) -> None:
        """Списать с баланса счета"""
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if self.balance - amount < 0:
            raise InsufficientFundsError("Insufficient balance")
        self.balance -= amount
        self.updated_at = datetime.now()

    def update_name(self, new_name: str) -> None:
        """Обновить полное имя"""
        if len(new_name) < 2:
            raise ValueError("Full name must be at least 2 characters")
        self.name = new_name
        self.updated_at = datetime.now()

    def activate(self) -> None:
        """Активировать счет"""
        self.is_active = True
        self.updated_at = datetime.now()

    def deactivate(self) -> None:
        """Деактивировать счет"""
        self.is_active = False
        self.updated_at = datetime.now()
