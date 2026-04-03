import time
from uuid import uuid4

import pytest

from src.domain.auth.entities.user import User


@pytest.fixture
def user() -> User:
    return User(
        id=uuid4(),
        email="test@example.com",
        hashed_password="hashed_ps",
        full_name="Test User",
        is_active=True,
    )


def test_deactivate_sets_is_active_false(user: User) -> None:
    user.deactivate()
    assert user.is_active is False


def test_activate_sets_is_active_true(user: User) -> None:
    user.is_active = False
    user.activate()
    assert user.is_active is True


def test_actual_update_at(user: User) -> None:
    before = user.updated_at
    time.sleep(0.001)
    user.deactivate()
    assert user.updated_at > before


def test_email_update_correct(user: User) -> None:
    new_email = "test2@example.com"
    before = user.updated_at
    time.sleep(0.001)
    user.update_email(new_email)
    assert user.email == new_email
    assert user.updated_at > before


def test_email_update_uncorrect(user: User) -> None:
    new_email = "123@test@4231"
    with pytest.raises(ValueError):
        user.update_email(new_email=new_email)


def test_update_full_name_correct(user: User) -> None:
    before = user.updated_at
    new_full_name = "Test Test 2"
    time.sleep(0.001)
    user.update_full_name(new_full_name)
    assert user.full_name == new_full_name
    assert user.updated_at > before


def test_update_full_name_uncorrect_null(user: User) -> None:
    new_full_name = ""
    with pytest.raises(ValueError):
        user.update_full_name(new_full_name=new_full_name)


def test_update_full_name_uncorrect_one(user: User) -> None:
    new_full_name = "2"
    with pytest.raises(ValueError):
        user.update_full_name(new_full_name)
