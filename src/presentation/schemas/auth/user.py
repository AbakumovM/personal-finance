from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, field_validator


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Пароль должен быть минимум 8 символов")
        has_upper = any(c.isupper() for c in v)
        has_lower = any(c.islower() for c in v)
        has_digit = any(c.isdigit() for c in v)
        has_special = any(c in "!@#$%^&*(),.?\":{}|<>_\\-+=\\[\\]\\;'`~" for c in v)

        if not has_upper:
            raise ValueError("Пароль должен имметь минимум одну заглавную букву")
        if not has_lower:
            raise ValueError("Пароль должен иметь миниму одну прописную букву")
        if not has_digit:
            raise ValueError("Пароль должен иметь минимум одну цифру")
        if not has_special:
            raise ValueError("Пароль должен иметь минимум один специальныц символ")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    full_name: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
