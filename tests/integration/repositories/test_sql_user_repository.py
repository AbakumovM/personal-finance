from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.auth.entities.user import User
from src.infrastructure.database.repositories.auth.use_repository import SQLUserRepository


def make_user(email: str = "testing@example.com") -> User:
    return User(
        id=uuid4(), email=email, hashed_password="hashed_pw", full_name="Test User", is_active=True
    )


async def test_create_user_success(session: AsyncSession) -> None:
    repo = SQLUserRepository(session)
    user = make_user()
    created = await repo.create(user)
    assert user.email == created.email
    assert user.id == created.id


async def test_get_by_id_returns_none(session: AsyncSession) -> None:
    repo = SQLUserRepository(session)
    id = uuid4()
    user = await repo.get_by_id(user_id=id)
    assert user is None


async def test_get_by_id_returns_correct_user(session: AsyncSession) -> None:
    repo = SQLUserRepository(session)
    user = make_user()
    await repo.create(user)
    get_user = await repo.get_by_id(user_id=user.id)
    assert get_user is not None
    assert get_user.email == user.email


async def test_get_by_email_returns_none(session: AsyncSession) -> None:
    repo = SQLUserRepository(session)
    email_test = "test@example.com"
    user = await repo.get_by_email(email_test)
    assert user is None


async def test_get_by_email_returns_correct_user(session: AsyncSession) -> None:
    repo = SQLUserRepository(session)
    user = make_user()
    await repo.create(user)
    get_user = await repo.get_by_email(email=user.email)
    assert get_user is not None
    assert get_user.email == user.email


async def test_updated_user_correct(session: AsyncSession) -> None:
    repo = SQLUserRepository(session)
    user_1 = make_user()
    created_user = await repo.create(user_1)
    created_user.email = "new_email@example.com"
    created_user.full_name = "Mikhail"
    update_user = await repo.update(created_user)
    assert update_user.email != user_1.email
    assert update_user.full_name != user_1.full_name
    assert update_user.email == created_user.email
    assert update_user.full_name == created_user.full_name


async def test_updated_not_found_user(session: AsyncSession) -> None:
    repo = SQLUserRepository(session)
    user = make_user()
    with pytest.raises(ValueError):
        await repo.update(user)


async def test_deleted_user_correct(session: AsyncSession) -> None:
    repo = SQLUserRepository(session)
    user_1 = make_user()
    await repo.create(user_1)
    created_user = await repo.get_by_id(user_id=user_1.id)
    assert created_user is not None
    await repo.delete(user_id=created_user.id)
    user = await repo.get_by_id(user_id=created_user.id)
    assert user is None


async def test_deleted_user_not_found(session: AsyncSession) -> None:
    repo = SQLUserRepository(session=session)
    await repo.delete(user_id=uuid4())
