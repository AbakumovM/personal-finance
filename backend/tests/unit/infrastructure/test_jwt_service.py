from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch
from uuid import UUID, uuid4

import pytest
from jose import jwt

from src.infrastructure.exceptions.jwt_exceptions import InvalidTokenError, TokenExpiredError
from src.infrastructure.services.jwt_service import JWTService

SECRET = "secret-key"
ALGORITHM = "HS256"
EXPIRE_MINUTES = 30


@pytest.fixture
def mock_jwt_service() -> MagicMock:
    config = MagicMock()
    config.secret_key = SECRET
    config.algorithm = ALGORITHM
    config.access_token_expire_minutes = EXPIRE_MINUTES
    return config


@pytest.fixture
def jwt_service(mock_jwt_service: MagicMock) -> JWTService:
    with patch("src.infrastructure.services.jwt_service.app_configs") as mock_config:
        mock_config.jwt = mock_jwt_service
        service = JWTService()
        yield service


def make_token(
    user_id: str = str(uuid4()),
    token_type: str = "access",
    expired: bool = False,
    exclude_sub: bool = False,
) -> str:

    exp = datetime.now(UTC) + (
        timedelta(minutes=-1) if expired else timedelta(minutes=EXPIRE_MINUTES)
    )
    payload = {"exp": exp, "type": token_type}
    if not exclude_sub:
        payload["sub"] = user_id
    return jwt.encode(payload, SECRET, algorithm=ALGORITHM)


def test_create_access_token_returns_string(jwt_service: JWTService) -> None:
    user_id = uuid4()
    token = jwt_service.create_access_token(user_id)
    assert token != ""
    assert isinstance(token, str)


def test_create_access_token_contains_user_id(jwt_service: JWTService) -> None:
    user_id = uuid4()
    token = jwt_service.create_access_token(user_id)
    sub_user_id = jwt_service.verify_token(token)
    assert user_id == sub_user_id
    assert isinstance(sub_user_id, UUID)


def test_verify_token_returns_uuid(jwt_service: JWTService) -> None:
    user_id = uuid4()
    token = make_token(str(user_id))
    is_valid = jwt_service.verify_token(token)
    assert user_id == is_valid


def test_verify_token_expired_raises(jwt_service: JWTService) -> None:
    token = make_token(expired=True)
    with pytest.raises(TokenExpiredError):
        jwt_service.verify_token(token)


def test_verify_token_invalid_string_raises(jwt_service: JWTService) -> None:
    with pytest.raises(InvalidTokenError):
        jwt_service.verify_token("test_token")


def test_verify_token_wrong_type_raises(jwt_service: JWTService) -> None:
    token = make_token(token_type="refresh")
    with pytest.raises(InvalidTokenError):
        jwt_service.verify_token(token)


def test_verify_token_missing_sub_raises(jwt_service: JWTService) -> None:
    token = make_token(exclude_sub=True)
    with pytest.raises(InvalidTokenError):
        jwt_service.verify_token(token)
