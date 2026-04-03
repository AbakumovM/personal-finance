from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, field_validator


class CreateUserDTO(BaseModel):
    """DTO для создания нового пользователя"""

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

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, v: str) -> str:
        if len(v.strip()) < 2:
            raise ValueError("Имя должно быть минимум 2 символа")
        return v.strip()


class UserDTO(BaseModel):
    """DTO для передачи данных пользователя"""

    id: UUID
    email: EmailStr
    full_name: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class LoginDTO(BaseModel):
    """DTO для входа пользователя"""

    email: EmailStr
    password: str
