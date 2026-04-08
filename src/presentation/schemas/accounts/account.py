from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from src.domain.accounts.value_objects.account_type import AccountType
from src.domain.accounts.value_objects.currency import Currency


class AccountCreateRequest(BaseModel):

    name: str
    account_type: AccountType
    currency: Currency
    balance: Decimal = Field(default=Decimal("0"))


class AccountUpdateRequest(BaseModel):

    name: str | None = None
    is_active: bool | None = None


class AccountResponse(BaseModel):

    id: UUID
    user_id: UUID
    name: str
    account_type: AccountType
    currency: Currency
    balance: Decimal
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)