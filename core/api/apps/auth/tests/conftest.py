"""Общие фикстуры для тестов авторизации."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from core.api.apps.auth.models import User
from core.api.apps.auth.service_v1 import AuthService
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.security.services.user_security import UserSecurityService


@pytest.fixture(scope="session")
def app() -> FastAPI:
    """
    Возвращает экземпляр FastAPI приложения
    """
    from fastapi import FastAPI

    return FastAPI()


@pytest.fixture
async def async_client(app: FastAPI) -> AsyncClient:
    """
    Возвращает асинхронный HTTP клиент
    """
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
def user() -> User:
    """
    Возвращает тестового пользователя
    """
    user = User(
        login="test_user",
        email="test@example.com",
        UUID="test-uuid-123",
        suppliers=["supplier1", "supplier2"],
        current_supplier={"id": "supplier1", "name": "Supplier 1"},
        services=["service1", "service2"],
    )
    return user


@pytest.fixture
def auth_service() -> AuthService:
    """
    Возвращает сервис авторизации для тестов
    """
    # Создаём моки для всех зависимостей
    mock_user_repo = MagicMock(spec=UserMongoRepository)
    mock_user_repo.get_user_by_login = AsyncMock()
    mock_user_repo.save_user = AsyncMock()

    mock_security_service = MagicMock(spec=UserSecurityService)
    mock_security_service.create_token_data_by_user = MagicMock()
    mock_security_service.delete_user_tokens = AsyncMock()

    mock_client1c = MagicMock()
    mock_client1c.get = AsyncMock()
    mock_client1c.get_user_services = AsyncMock()
    mock_client1c.get_cities = AsyncMock()
    mock_client1c.get_user_suppliers = AsyncMock()

    mock_sms_service = MagicMock()
    mock_sms_service.send_sms = AsyncMock()
    mock_sms_service.get_sms_status = AsyncMock()

    # Мок для CorPortal протокола
    mock_corportal_service = MagicMock()
    mock_corportal_service.get_wares_groups = AsyncMock()
    mock_corportal_service.check_supplier_exists = AsyncMock()
    mock_corportal_service.get = AsyncMock()

    # Создаём экземпляр сервиса с моками
    service = AuthService(
        _user_repository=mock_user_repo,
        _user_security_service=mock_security_service,
        _client1c_service=mock_client1c,
        _sms_service=mock_sms_service,
        _corportal_service=mock_corportal_service,
    )

    return service


@pytest.fixture(autouse=True)
def mock_mongodb_engine():
    """Мок MongoDB engine для исключения реальных обращений к базе данных."""
    engine_mock = MagicMock()
    engine_mock.save = AsyncMock()
    engine_mock.save_all = AsyncMock()
    engine_mock.delete = AsyncMock()
    engine_mock.find = AsyncMock(return_value=[])
    engine_mock.find_one = AsyncMock(return_value=None)

    with patch("core.srv.db.mongodb.engine", engine_mock):
        yield engine_mock
