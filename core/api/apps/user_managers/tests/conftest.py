"""Фикстуры для тестов user_managers"""

from unittest.mock import AsyncMock, patch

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

    # FIXME-004: Патчим внутренние методы RequestVerificationService
    # чтобы обойти всю авторизацию для тестов

    # Создаем фейкового пользователя
    mock_user = User(
        login="test@test.com",
        email="test@test.com",
        UUID="test-uuid",
        inn="123456789012",
        roles=[ObjectId()],
    )
    object.__setattr__(mock_user, "id", ObjectId())

    async def mock_verify_token_header(*args, **kwargs):
        """Mock that bypasses all verification"""
        return None

    async def mock_get_user_by_token(*args, **kwargs):
        """Return fake user"""
        return mock_user

    async def mock_has_access(*args, **kwargs):
        """Always grant access"""
        return True

    # Патчим все методы верификации
    with patch.object(
        RequestVerificationService, "verify_token_header", new=AsyncMock(side_effect=mock_verify_token_header)
    ):
        with patch.object(
            RequestVerificationService, "verify_token_auth", new=AsyncMock(side_effect=mock_verify_token_header)
        ):
            with patch.object(RequestVerificationService, "_get_user_by_token", new=AsyncMock(return_value=mock_user)):
                with patch.object(
                    RequestVerificationService, "_has_access", new=AsyncMock(side_effect=mock_has_access)
                ):
                    # Добавляем Authorization header по умолчанию для всех запросов
                    headers = {"Authorization": "JWT test-token"}

                    async with AsyncClient(app=app, base_url="http://test", headers=headers) as client:
                        yield client
