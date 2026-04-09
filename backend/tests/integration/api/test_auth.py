from datetime import UTC, datetime, timedelta
from uuid import uuid4

from httpx import AsyncClient
from jose import jwt

from src.infrastructure.config.settings import app_configs


async def test_register_success(async_client: AsyncClient) -> None:
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "email": "new@example.com",
            "password": "Password1!",
            "full_name": "New User",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@example.com"
    assert data["full_name"] == "New User"
    assert data["is_active"] is True
    assert "id" in data


async def test_register_email_409(async_client: AsyncClient) -> None:
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "email": "new@example.com",
            "password": "Password1!",
            "full_name": "New User",
        },
    )
    assert response.status_code == 409


async def test_register_uncorrect_email_422(async_client: AsyncClient) -> None:
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "email": "newexample.com",
            "password": "Password1!",
            "full_name": "New User",
        },
    )
    assert response.status_code == 422


async def test_register_uncorrect_password_422(async_client: AsyncClient) -> None:
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "email": "weak@example.com",
            "password": "weak",
            "full_name": "User",
        },
    )
    assert response.status_code == 422


async def test_login_success(async_client: AsyncClient) -> None:
    user = {
        "email": "new1@example.com",
        "password": "Password1!",
        "full_name": "New User",
    }
    await async_client.post("/api/v1/auth/register", json=user)
    respons = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": "new1@example.com",
            "password": "Password1!",
        },
    )

    assert respons.status_code == 200
    data = respons.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


async def test_login_uncorrent_password_401(async_client: AsyncClient) -> None:
    user = {
        "email": "new1@example.com",
        "password": "Password1!",
        "full_name": "New User",
    }
    await async_client.post("/api/v1/auth/register", json=user)
    respons = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": "new1@example.com",
            "password": "Password2!",
        },
    )
    assert respons.status_code == 401


async def test_login_unknown_email_404(async_client: AsyncClient) -> None:
    user = {
        "email": "new1@example.com",
        "password": "Password1!",
        "full_name": "New User",
    }
    await async_client.post("/api/v1/auth/register", json=user)
    respons = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": "new2@example.com",
            "password": "Password1!",
        },
    )
    assert respons.status_code == 404


async def test_get_me_success(async_client: AsyncClient, registered_user: dict) -> None:
    login = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    token = login.json()["access_token"]

    response = await async_client.get("/api/v1/auth/me", headers={"Authorization": token})
    assert response.status_code == 200
    assert response.json()["email"] == registered_user["email"]


async def test_get_me_returns_correct_user_data(
    async_client: AsyncClient, registered_user: dict
) -> None:
    login = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    token = login.json()["access_token"]

    response = await async_client.get("/api/v1/auth/me", headers={"Authorization": token})
    assert response.status_code == 200
    result = response.json()
    assert result["email"] == registered_user["email"]
    assert result["full_name"] == registered_user["full_name"]
    assert result["is_active"] == registered_user["is_active"]
    assert "id" in result
    assert "created_at" in result
    assert "updated_at" in result


async def test_get_me_without_token_returns_401(async_client: AsyncClient) -> None:
    response = await async_client.get("/api/v1/auth/me")
    assert response.status_code == 401


async def test_get_me_invalid_token_returns_401(async_client: AsyncClient) -> None:
    response = await async_client.get(
        "/api/v1/auth/me", headers={"Authorization": "invalid.token.here"}
    )
    assert response.status_code == 401


async def test_get_me_expired_token_returns_401(async_client: AsyncClient) -> None:
    token = jwt.encode(
        {"sub": str(uuid4()), "exp": datetime.now(UTC) - timedelta(minutes=1), "type": "access"},
        app_configs.jwt.secret_key,
        algorithm=app_configs.jwt.algorithm,
    )
    response = await async_client.get("/api/v1/auth/me", headers={"Authorization": token})
    assert response.status_code == 401
