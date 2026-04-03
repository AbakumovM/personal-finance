from pydantic import BaseModel

from src.application.auth.dto.user_dto import UserDTO


class AuthResponseDTO(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserDTO
