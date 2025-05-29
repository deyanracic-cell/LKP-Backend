from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient

from core.api.apps.auth.containers import AuthContainer
from core.api.apps.auth.models import User
from core.api.apps.auth.service_v1 import AuthService
from core.srv.services.security.containers import SecurityAppContainer
from core.srv.services.security.schemas.token import SecurityTokenData
from core.srv.services.security.services.user_security import UserSecurityService


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test case."""
    import asyncio

    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_user():
    return User(
        login="test_user",
        hashed_password="hashed_password",
        email="test@example.com",
        name="Test User",
        services=["service1", "service2"],
        suppliers=["supplier1", "supplier2"],
        current_supplier={"id": "supplier1", "name": "Supplier 1"},
        phone="+79001234567",
        not_use_phone=False,
        UUID="test-uuid",
    )


@pytest.fixture
def user():
    """Фикстура пользователя для тестов."""
    return User(
        login="test_user",
        hashed_password="hashed_password",
        email="test@example.com",
        name="Test User",
        services=["service1", "service2"],
        suppliers=["supplier1", "supplier2"],
        current_supplier={"id": "supplier1", "name": "Supplier 1"},
        phone="+79001234567",
        not_use_phone=False,
        UUID="test-uuid",
    )


@pytest.fixture
def auth_service():
    """Фикстура сервиса авторизации для тестов."""
    user_repository = AsyncMock()
    user_security_service = AsyncMock()
    client1c = AsyncMock()

    service = AuthService()
    service._user_repository = user_repository
    service._user_security_service = user_security_service
    service._client1C = client1c

    return service


@pytest.fixture
def mock_auth_service():
    service = AsyncMock(spec=AuthService)
    service.login = AsyncMock()
    return service


@pytest.fixture
def mock_security_service():
    service = AsyncMock(spec=UserSecurityService)
    service.get_user_by_token = AsyncMock()
    return service


@pytest.fixture
def mock_token_data():
    return SecurityTokenData(access_token="test_access_token", refresh_token="test_refresh_token", expires_in=3600)


@pytest.fixture
def app(mock_auth_service, mock_security_service):
    """Фикстура приложения FastAPI для тестов."""
    from core.app import app

    app.dependency_overrides[AuthContainer.auth_service] = lambda: mock_auth_service
    app.dependency_overrides[SecurityAppContainer.user_security_service] = lambda: mock_security_service
    return app


@pytest.fixture
def test_client(app):
    """Фикстура тестового клиента для тестов."""
    return TestClient(app)


@pytest.fixture
async def async_client(app):
    """Фикстура асинхронного клиента для тестов."""
    async with AsyncClient(app=app, base_url="http://testserver") as client:
        yield client


@pytest.fixture
def user_token():
    """Фикстура токена пользователя для тестов с авторизацией."""
    return "test_token"
