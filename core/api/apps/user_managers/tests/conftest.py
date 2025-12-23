"""Фикстуры для тестов user_managers"""

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.app import app as fastapi_app
from core.srv.security.dependencies import RequestVerificationService


@pytest.fixture(scope="session")
def app() -> FastAPI:
    """Возвращает экземпляр FastAPI приложения"""
    return fastapi_app


@pytest.fixture
async def async_client(app: FastAPI) -> AsyncClient:
    """Возвращает асинхронный HTTP клиент с обходом авторизации"""

    # Создаем фейкового пользователя
    mock_user = User(
        login="test@test.com",
        email="test@test.com",
        UUID="test-uuid",
        inn="123456789012",
        roles=[ObjectId()],
    )
    object.__setattr__(mock_user, "id", ObjectId())

    async def mock_verify_token_header():
        """Mock dependency that bypasses token verification"""
        return mock_user

    async def mock_verify_token_auth():
        """Mock dependency that bypasses auth verification"""
        return mock_user

    # Переопределяем зависимости FastAPI для тестов
    app.dependency_overrides[RequestVerificationService.verify_token_header] = mock_verify_token_header
    app.dependency_overrides[RequestVerificationService.verify_token_auth] = mock_verify_token_auth

    # Добавляем Authorization header для совместимости
    headers = {"Authorization": "JWT test-token"}

    async with AsyncClient(app=app, base_url="http://test", headers=headers) as client:
        yield client

    # Очищаем переопределения после тестов
    app.dependency_overrides.clear()
