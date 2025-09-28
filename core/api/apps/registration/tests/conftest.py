"""Общие фикстуры для тестов registration."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from core.api.apps.registration.models import PartnerType
from core.api.apps.registration.schemas.body import RegistrationPartnerBody
from core.api.apps.registration.service_v1 import RegistrationService
from core.srv.jobs.load_wares_groups_from_kafka import UploadWaresGroupsAppContainer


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
    mock_client1c = MagicMock()
    mock_client1c.get = AsyncMock()
    mock_client1c.post = AsyncMock()

    mock_corportal = MagicMock()
    mock_corportal.register_partner = AsyncMock()
    mock_corportal.check_supplier_exists = AsyncMock()

    mock_dadata = MagicMock()
    mock_dadata.suggest_party = AsyncMock()
    mock_dadata.find_bank = AsyncMock()

    mock_idoc = MagicMock()
    mock_idoc.check_supplier_status = AsyncMock()

    mock_wares_group_repository = MagicMock()
    mock_wares_group_repository.get_by_segment_or_groupcode = AsyncMock()

    # Создаём экземпляр сервиса с моками
    service = RegistrationService(
        client1c_service=mock_client1c,
        corportal_service=mock_corportal,
        dadata_service=mock_dadata,
        idoc_service=mock_idoc,
        wares_group_repository=mock_wares_group_repository,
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
    engine_mock.save_all = AsyncMock()  # Now async in the service
    engine_mock.delete = AsyncMock()
    engine_mock.find = AsyncMock(return_value=[])
    engine_mock.find_one = AsyncMock(return_value=None)

    with patch("core.api.apps.registration.service_v1.engine", engine_mock):
        yield engine_mock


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
