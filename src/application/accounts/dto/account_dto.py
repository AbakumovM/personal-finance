from datetime import datetime
from decimal import Decimal
from typing import Self
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator

from src.domain.accounts.value_objects.account_type import AccountType
from src.domain.accounts.value_objects.currency import Currency


class CreateAccountDTO(BaseModel):

    name: str
    account_type: AccountType
    currency: Currency
    balance: Decimal = Field(default=Decimal("0"))

    @field_validator("name")
    @classmethod
    def validation_name(cls, v: str) -> str:
        if len(v.strip()) < 2:
            raise ValueError("Full name must be at least 2 characters")
        return v.strip()

    @field_validator("balance")
    @classmethod
    def validation_balance(cls, v: Decimal) -> Decimal:
        if v < 0:
            raise ValueError("The opening balance cannot be negative")
        return v


class UpdateAccountDTO(BaseModel):

    name: str | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def check_at_least_one_field(self) -> Self:
        if self.name is None and self.is_active is None:
            raise ValueError("You must specify at least one field to update")
        return self


class AccountDTO(BaseModel):

    id: UUID
    user_id: UUID
    name: str
    account_type: AccountType
    currency: Currency
    balance: Decimal
    is_active: bool
    created_at: datetime
    updated_at: datetime
