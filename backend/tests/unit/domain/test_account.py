from decimal import Decimal
from uuid import uuid4

import pytest

from src.domain.accounts.entities.account import Account
from src.domain.accounts.exceptions.account_exceptions import InsufficientFundsError
from src.domain.accounts.value_objects.account_type import AccountType
from src.domain.accounts.value_objects.currency import Currency


@pytest.fixture
def account() -> Account:
    return Account(
        id=uuid4(),
        user_id=uuid4(),
        name="test account",
        account_type=AccountType.CASH,
        currency=Currency.RUB,
        balance=Decimal("100"),
        is_active=True,
    )


def test_deposit_increases_balance(account: Account) -> None:
    account.deposit(Decimal("100"))
    assert account.balance == 200


def test_deposit_zero_raises(account: Account) -> None:
    with pytest.raises(ValueError):
        account.deposit(Decimal("0"))


def test_deposit_negative_raises(account: Account) -> None:
    with pytest.raises(ValueError):
        account.deposit(Decimal("-100"))


def test_withdraw_decreases_balance(account: Account) -> None:
    account.withdraw(Decimal("50"))
    assert account.balance == 50


def test_withdraw_insufficient_funds_raises(account: Account) -> None:
    account.balance = 0
    with pytest.raises(InsufficientFundsError):
        account.withdraw(Decimal("50"))


def test_withdraw_zero_raises(account: Account) -> None:
    with pytest.raises(ValueError):
        account.withdraw(Decimal("0"))


def test_update_name_valid(account: Account) -> None:
    new_name = "new test name"
    account.update_name(new_name)
    assert account.name == new_name


def test_update_name_too_short_raises(account: Account) -> None:
    with pytest.raises(ValueError):
        account.update_name("u")


def test_deactivate_sets_is_active_false(account: Account) -> None:
    account.deactivate()
    assert account.is_active is False


def test_activate_sets_is_active_true(account: Account) -> None:
    account.is_active = False
    account.activate()
    assert account.is_active is True
