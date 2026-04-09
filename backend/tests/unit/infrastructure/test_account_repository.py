from datetime import datetime
from decimal import Decimal
from unittest.mock import MagicMock
from uuid import uuid4

from src.domain.accounts.entities.account import Account
from src.domain.accounts.value_objects.account_type import AccountType
from src.domain.accounts.value_objects.currency import Currency
from src.infrastructure.database.models.accounts.account import AccountModel
from src.infrastructure.database.repositories.accounts.account_repository import (
    SQLAccountRepository,
)


def test_model_to_entity_maps_all_fields() -> None:
    model = AccountModel(
        id=uuid4(),
        user_id=uuid4(),
        name="test name",
        account_type="CASH",
        currency="RUB",
        balance=Decimal("100.00"),
        is_active=True,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )
    repo = SQLAccountRepository(session=MagicMock())
    entity = repo._model_to_entity(model)

    assert entity.id == model.id
    assert entity.user_id == model.user_id
    assert entity.name == model.name
    assert entity.account_type == AccountType.CASH
    assert entity.currency == Currency.RUB
    assert isinstance(entity.account_type, AccountType)
    assert isinstance(entity.currency, Currency)
    assert entity.balance == model.balance
    assert entity.is_active == model.is_active
    assert entity.created_at == model.created_at
    assert entity.updated_at == model.updated_at


def test_entity_to_model_maps_all_fields() -> None:
    entity = Account(
        id=uuid4(),
        user_id=uuid4(),
        name="test name",
        account_type=AccountType.CASH,
        currency=Currency.RUB,
        balance=Decimal("100.00"),
        is_active=True,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )
    repo = SQLAccountRepository(session=MagicMock())
    model = repo._entity_to_model(entity)

    assert entity.id == model.id
    assert entity.user_id == model.user_id
    assert entity.name == model.name
    assert model.account_type == "CASH"
    assert model.currency == "RUB"
    assert isinstance(model.account_type, str)
    assert isinstance(model.currency, str)
    assert entity.balance == model.balance
    assert entity.is_active == model.is_active
    assert entity.created_at == model.created_at
    assert entity.updated_at == model.updated_at
