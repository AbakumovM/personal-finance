import re
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID


@dataclass()
class User:
    id: UUID
    email: str
    hashed_password: str
    full_name: str
    is_active: bool
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def activate(self) -> None:
        """Активировать клиента"""
        self.is_active = True
        self.updated_at = datetime.now()

    def deactivate(self) -> None:
        """Деактивировать клиента"""
        self.is_active = False
        self.updated_at = datetime.now()

    def update_email(self, new_email: str) -> None:
        """Обновить email с валидацией"""
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, new_email):
            raise ValueError("Invalid email format")
        self.email = new_email
        self.updated_at = datetime.now()

    def update_full_name(self, new_full_name: str) -> None:
        """Обновить полное имя"""
        if not new_full_name or len(new_full_name) < 2:
            raise ValueError("Full name must be at least 2 characters")
        self.full_name = new_full_name
        self.updated_at = datetime.now()
