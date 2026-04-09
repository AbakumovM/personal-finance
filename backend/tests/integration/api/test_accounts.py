from uuid import uuid4

import pytest
from httpx import AsyncClient


@pytest.fixture
async def auth_token(async_client: AsyncClient, registered_user: dict) -> str:
    result = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    return result.json()["access_token"]


@pytest.fixture
async def created_account(async_client: AsyncClient, auth_token: str) -> dict:
    result = await async_client.post(
        "/api/v1/accounts/",
        headers={"Authorization": auth_token},
        json={"name": "Test account", "account_type": "CASH", "currency": "RUB"},
    )
    return result.json()


async def test_create_account_success(
    async_client: AsyncClient, auth_token: str, registered_user: dict
) -> None:
    result = await async_client.post(
        "/api/v1/accounts/",
        headers={"Authorization": auth_token},
        json={"name": "Test account", "account_type": "CASH", "currency": "RUB"},
    )
    assert result.status_code == 201
    account = result.json()
    assert account["name"] == "Test account"
    assert account["account_type"] == "CASH"
    assert account["currency"] == "RUB"
    assert account["is_active"] is True
    assert account["user_id"] == registered_user["id"]
    assert "created_at" in account
    assert "updated_at" in account
    assert "balance" in account


async def test_create_account_unauthorized(async_client: AsyncClient) -> None:
    result = await async_client.post(
        "/api/v1/accounts/",
        json={"name": "Test account", "account_type": "CASH", "currency": "RUB"},
    )
    assert result.status_code == 401


async def test_create_account_invalid_type(async_client: AsyncClient, auth_token: str) -> None:
    result = await async_client.post(
        "/api/v1/accounts/",
        headers={"Authorization": auth_token},
        json={"name": "Test account", "account_type": "casr", "currency": "RUB"},
    )
    assert result.status_code == 422


async def test_create_account_invalid_currency(async_client: AsyncClient, auth_token: str) -> None:
    result = await async_client.post(
        "/api/v1/accounts/",
        headers={"Authorization": auth_token},
        json={"name": "Test account", "account_type": "CASH", "currency": "sub"},
    )
    assert result.status_code == 422


async def test_get_user_accounts_success(async_client: AsyncClient, auth_token: str) -> None:
    result = await async_client.get(
        "/api/v1/accounts/",
        headers={"Authorization": auth_token},
    )
    assert result.status_code == 200
    accounts = result.json()
    assert isinstance(accounts, list)


async def test_get_user_accounts_unauthorized(async_client: AsyncClient) -> None:
    result = await async_client.get(
        "/api/v1/accounts/",
    )
    assert result.status_code == 401


async def test_get_account_success(
    async_client: AsyncClient, auth_token: str, created_account: dict
) -> None:
    result = await async_client.get(
        f"/api/v1/accounts/{created_account['id']}",
        headers={"Authorization": auth_token},
    )
    assert result.status_code == 200


async def test_get_account_not_found(async_client: AsyncClient, auth_token: str) -> None:
    result = await async_client.get(
        f"/api/v1/accounts/{uuid4()}",
        headers={"Authorization": auth_token},
    )
    assert result.status_code == 404


async def test_get_account_access_denied(async_client: AsyncClient, created_account: dict) -> None:
    payload = {
        "email": f"fixture-{uuid4().hex[:8]}@example.com",
        "password": "Password1!",
        "full_name": "Fixture User",
    }
    await async_client.post("/api/v1/auth/register", json=payload)

    result = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )
    token = result.json()["access_token"]

    result_get_account = await async_client.get(
        f"/api/v1/accounts/{created_account['id']}",
        headers={"Authorization": token},
    )
    assert result_get_account.status_code == 403


async def test_update_account_success(
    async_client: AsyncClient, auth_token: str, created_account: dict
) -> None:
    result = await async_client.put(
        f"/api/v1/accounts/{created_account['id']}",
        headers={"Authorization": auth_token},
        json={"name": "new name account"},
    )
    assert result.status_code == 200
    account_update = result.json()
    assert account_update["name"] != created_account["name"]


async def test_update_account_not_found(async_client: AsyncClient, auth_token: str) -> None:
    result = await async_client.put(
        f"/api/v1/accounts/{uuid4()}",
        headers={"Authorization": auth_token},
        json={"name": "new name account"},
    )
    assert result.status_code == 404


async def test_update_account_access_denied(
    async_client: AsyncClient, created_account: dict
) -> None:
    payload = {
        "email": f"fixture-{uuid4().hex[:8]}@example.com",
        "password": "Password1!",
        "full_name": "Fixture User",
    }
    await async_client.post("/api/v1/auth/register", json=payload)

    result = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )
    token = result.json()["access_token"]

    result_put = await async_client.put(
        f"/api/v1/accounts/{created_account['id']}",
        json={"name": "new name account"},
        headers={"Authorization": token},
    )
    assert result_put.status_code == 403


async def test_delete_account_success(
    async_client: AsyncClient, auth_token: str, created_account: dict
) -> None:
    result = await async_client.delete(
        f"/api/v1/accounts/{created_account['id']}", headers={"Authorization": auth_token}
    )
    assert result.status_code == 204


async def test_delete_account_not_found(async_client: AsyncClient, auth_token: str) -> None:
    result = await async_client.delete(
        f"/api/v1/accounts/{uuid4()}", headers={"Authorization": auth_token}
    )
    assert result.status_code == 404


async def test_delete_account_access_denied(
    async_client: AsyncClient, created_account: dict
) -> None:
    payload = {
        "email": f"fixture-{uuid4().hex[:8]}@example.com",
        "password": "Password1!",
        "full_name": "Fixture User",
    }
    await async_client.post("/api/v1/auth/register", json=payload)

    result = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )
    token = result.json()["access_token"]

    result_delete = await async_client.delete(
        f"/api/v1/accounts/{created_account['id']}",
        headers={"Authorization": token},
    )
    assert result_delete.status_code == 403
