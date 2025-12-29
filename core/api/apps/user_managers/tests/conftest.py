"""
Фикстуры для тестов user_managers с отключенной авторизацией
"""

from unittest.mock import patch

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.app import app as fastapi_app


@pytest.fixture(scope="session")
def app() -> FastAPI:
    """
    Возвращает экземпляр FastAPI приложения
    """
    return fastapi_app


@pytest.fixture
def mock_auth_user_for_um() -> User:
    """
    Возвращает мок пользователя для тестов user_managers
    """
    user_id = ObjectId()
    return User(
        id=user_id,
        login="test_um@test.com",
        email="test_um@test.com",
        phone="79001234567",
        name="Test User Manager",
        UUID="test-uuid-um-123",
        suppliers=[{"supplier_code": "105980", "value": "Test Company"}],
        current_supplier={"name": "Test Company"},
        roles=[],
    )


@pytest.fixture
async def async_client(mock_auth_user_for_um: User) -> AsyncClient:
    """
    Переопределяет async_client для тестов user_managers с полным обходом авторизации
    Патчит методы на уровне класса чтобы работало для всех экземпляров (Factory pattern)
    """
    from core.srv.services.security.services.security import SecurityService
    from core.srv.services.security.services.user_security import UserSecurityService

    # Создаём mock функции
    def mock_decode_token(self, token: str):
        return {"user": mock_auth_user_for_um.login, "type": "access", "tokenType": "access"}

    def mock_verify_access_token(self, access_token: str):
        # Просто возвращаем payload без проверок
        return {"user": mock_auth_user_for_um.login, "type": "access", "tokenType": "access"}

    async def mock_get_user_by_token(self, token: str):
        return mock_auth_user_for_um

    async def mock_get_user_by_token_payload(self, payload: dict):
        return mock_auth_user_for_um

    async def mock_has_access_by_request(self, user: User, request):
        return True

    # Патчим методы на уровне классов (чтобы работало для всех экземпляров)
    with (
        patch.object(SecurityService, "_decode_token", mock_decode_token),
        patch.object(SecurityService, "verify_access_token", mock_verify_access_token),
        patch.object(UserSecurityService, "get_user_by_token", mock_get_user_by_token),
        patch.object(UserSecurityService, "_get_user_by_token_payload", mock_get_user_by_token_payload),
        patch.object(UserSecurityService, "has_access_by_request", mock_has_access_by_request),
    ):
        # Создаём токен для запросов
        from core.srv.services.security.containers import SecurityAppContainer

        user_security_service_instance = SecurityAppContainer.user_security_service()
        token_data = user_security_service_instance.create_token_data_by_user(user=mock_auth_user_for_um)
        auth_token = f"JWT {token_data.access_token}"

        async with AsyncClient(
            transport=ASGITransport(app=fastapi_app),
            base_url="http://test",
            headers={"Authorization": auth_token},
        ) as client:
            yield client
