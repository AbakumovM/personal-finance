from typing import cast

from passlib.context import CryptContext

from src.application.common.interfaces.password_service import IPasswordService


class PasswordService(IPasswordService):

    def __init__(self):
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def hash_password(self, password: str) -> str:
        return cast(str, self.pwd_context.hash(password))

    def verify_password(self, password: str, hashed_password: str) -> bool:  # type: ignore

        return self.pwd_context.verify(password, hashed_password)
