"""Общие фикстуры для тестов registration."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from core.api.apps.registration.models import PartnerType
from core.api.apps.registration.schemas.body import RegistrationPartnerBody
from core.api.apps.registration.service_v1 import RegistrationService
from core.srv.jobs.load_wares_groups_from_kafka import UploadWaresGroupsAppContainer
from core.srv.services.client_1c.services.client_1c import Client1cService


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
    async with AsyncClient(base_url="http://test") as client:
        yield client


@pytest.fixture
def registration_service() -> RegistrationService:
    """
    Возвращает сервис регистрации для тестов с замоканными зависимостями
    """
    # Создаём моки для всех зависимостей
    mock_client1c_container = MagicMock()
    mock_client1c = MagicMock(spec=Client1cService)
    mock_client1c.get = AsyncMock()
    mock_client1c.post = AsyncMock()
    mock_client1c_container.service.return_value = mock_client1c

    # Создаем правильную структуру для client_corportal_container
    # В сервисе он используется напрямую без .service()
    mock_client_corportal = MagicMock()
    mock_client_corportal.get = AsyncMock()
    mock_client_corportal.post = AsyncMock()

    # Создаём экземпляр сервиса с моками
    service = RegistrationService(
        client1c_container=mock_client1c_container, client_corportal_container=mock_client_corportal
    )

    return service


@pytest.fixture
def sample_partner_type():
    """Возвращает тестовый тип партнера"""
    return PartnerType(code="supplier", name="Поставщик", active=True)


@pytest.fixture
def sample_registration_body():
    """Возвращает тестовые данные для регистрации"""
    return RegistrationPartnerBody(
        type="supplier",
        contract=True,
        inn="1234567890",
        name="Test Company",
        address="Test Address",
        job="Manager",
        lastname="Иванов",
        firstname="Иван",
        surname="Иванович",
        phone="+79001234567",
        email="test@example.com",
        password="password123",
        wares_group=["group1", "group2"],
        services=["service1", "service2"],
    )


@pytest.fixture(autouse=True)
def mock_mongodb_engine():
    """Мок MongoDB engine для исключения реальных обращений к базе данных."""
    engine_mock = MagicMock()
    engine_mock.save = AsyncMock()
    engine_mock.save_all = MagicMock()  # Not async in original code
    engine_mock.delete = AsyncMock()
    engine_mock.find = AsyncMock(return_value=[])
    engine_mock.find_one = AsyncMock(return_value=None)

    with patch("core.api.apps.registration.service_v1.engine", engine_mock):
        yield engine_mock


@pytest.fixture(autouse=True)
def mock_async_base_api():
    """Мок AsyncBaseApi для исключения реальных HTTP вызовов к DaData."""
    with patch("core.api.apps.registration.service_v1.AsyncBaseApi") as mock_api_class:
        mock_api_instance = MagicMock()
        mock_api_instance.post = AsyncMock()
        mock_api_class.return_value = mock_api_instance
        yield mock_api_instance


@pytest.fixture
def mock_dadata(mock_async_base_api):
    """Backwards compatible фикстура для DaData, использующая AsyncBaseApi."""
    # Создаем мок, который имитирует старое поведение DaData
    dadata_mock = MagicMock()

    # Мокируем suggest метод для совместимости с тестами
    def mock_suggest(query_type, query, count=10):
        # Имитируем поведение старого suggest метода
        if query == "1234567890":
            return [
                {
                    "data": {
                        "name": {"short_with_opf": "ООО Тест"},
                        "address": {"value": "г. Москва, ул. Тестовая, д. 1"},
                    }
                }
            ]
        return []

    # Мокируем find_by_id метод для банков
    def mock_find_by_id(name, query):
        if name == "bank" and query in ["044525225", "7707083893"]:
            return [{"name": {"short": "СБЕРБАНК"}, "bic": "044525225", "address": {"value": "г. Москва"}}]
        return []

    dadata_mock.suggest = MagicMock(side_effect=mock_suggest)
    dadata_mock.find_by_id = MagicMock(side_effect=mock_find_by_id)

    # Настраиваем AsyncBaseApi мок для возврата правильных данных
    def mock_post_response(*args, **kwargs):
        url = kwargs.get("url", "")
        payload = kwargs.get("json", {})

        if "suggest/party" in url:
            query = payload.get("query", "")
            if query == "1234567890":
                return {
                    "status_code": 200,
                    "body": {
                        "suggestions": [
                            {
                                "data": {
                                    "name": {"short_with_opf": "ООО Тест"},
                                    "address": {"value": "г. Москва, ул. Тестовая, д. 1"},
                                }
                            }
                        ]
                    },
                }
            return {"status_code": 200, "body": {"suggestions": []}}

        elif "findById/bank" in url:
            query = payload.get("query", "")
            if query in ["044525225", "7707083893"]:
                return {
                    "status_code": 200,
                    "body": {
                        "suggestions": [
                            {"name": {"short": "СБЕРБАНК"}, "bic": "044525225", "address": {"value": "г. Москва"}}
                        ]
                    },
                }
            return {"status_code": 200, "body": {"suggestions": []}}

        return {"status_code": 404, "body": {}}

    mock_async_base_api.post.side_effect = mock_post_response

    return dadata_mock


@pytest.fixture(autouse=True)
def mock_idoc1c():
    """Мок Idoc1C для исключения реальных API вызовов."""
    with patch("core.api.apps.registration.service_v1.Idoc1C") as mock_idoc_class:
        mock_idoc_instance = MagicMock()
        mock_idoc_class.return_value = mock_idoc_instance
        yield mock_idoc_instance


@pytest.fixture(autouse=True)
def mock_upload_wares_groups_container():
    """Мок UploadWaresGroupsAppContainer для исключения реальных обращений к сервису."""
    with patch.object(UploadWaresGroupsAppContainer, "service") as mock_service:
        mock_mongo_service = MagicMock()
        mock_mongo_service._wares_group_repository = MagicMock()
        mock_mongo_service._wares_group_repository.get_by_segment_or_groupcode = AsyncMock()
        mock_service.return_value = mock_mongo_service
        yield mock_mongo_service


@pytest.fixture
def sample_legitimacy_item():
    """Возвращает тестовый элемент легитимности"""
    from datetime import datetime

    from core.base.models import Legitimacy

    return Legitimacy(
        name="Тестовая лицензия",
        innerHTML="<p>Тестовый HTML контент</p>",
        priority=1,
        date=datetime.now(),
        enabled=True,
    )
