"""
Тестовые фикстуры для модуля мерчендайзинга.
"""

from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from core.api.apps.auth.models import User
from core.api.apps.merchandising.containers import MerchandisingContainer
from core.api.apps.merchandising.schemas.employee.body import MerchandiserCreate, MerchandiserUpdate
from core.api.apps.merchandising.services.v1.services import MerchandiserService
from core.srv.dependencies import get_user


@pytest.fixture
def test_user() -> User:
    """Тестовый пользователь для тестов мерчендайзинга."""
    return User(
        login="test_supplier",
        hashed_password="hashed_password",
        email="test@supplier.com",
        name="Test Supplier",
        services=["merchandising"],
        suppliers=["11508"],
        current_supplier={"id": "11508", "name": "Test Supplier"},
        phone="+79001234567",
        not_use_phone=False,
        UUID="test-supplier-uuid",
    )


@pytest.fixture
def mock_merchandiser_service() -> AsyncMock:
    """Мок сервиса мерчендайзеров для тестирования."""
    mock = AsyncMock(spec=MerchandiserService)
    mock.get_merchandisers_list = AsyncMock()
    mock.create_merchandiser = AsyncMock()
    mock.get_merchandiser_details = AsyncMock()
    mock.update_merchandiser = AsyncMock()
    mock.get_merchandiser_photo = AsyncMock()
    return mock


@pytest.fixture
def test_container(mock_merchandiser_service) -> MerchandisingContainer:
    """Тестовый контейнер с замоканным сервисом мерчендайзеров."""
    container = MerchandisingContainer()
    container.merchandiser_employee_service.override(mock_merchandiser_service)
    return container


@pytest.fixture
def test_app(test_container, test_user, sample_merchandiser_list_data, sample_merchandiser_detail_data) -> FastAPI:
    """Тестовое FastAPI приложение с замоканными зависимостями для мерчендайзинга."""
    app = FastAPI()

    # Подключаем контейнер
    app.containers = {"merchandising": test_container}

    # Переопределяем get_user
    def override_get_user():
        return test_user

    # Настраиваем моки с тестовыми данными
    service = test_container.merchandiser_employee_service()
    service.get_merchandisers_list.return_value = (sample_merchandiser_list_data, len(sample_merchandiser_list_data))
    service.create_merchandiser.return_value = sample_merchandiser_detail_data
    service.get_merchandiser_details.return_value = sample_merchandiser_detail_data
    service.update_merchandiser.return_value = sample_merchandiser_detail_data
    service.get_merchandiser_photo.return_value = {
        "photo": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQE..."
    }  # base64 stub

    # Подключаем роутер
    from core.api.apps.merchandising.routers.employee import v1_0

    app.include_router(v1_0, prefix="/api/v1.0")

    # Переопределяем зависимости
    app.dependency_overrides[get_user] = override_get_user

    # Wire контейнер
    test_container.wire(modules=["core.api.apps.merchandising.routers.employee"])

    return app


@pytest.fixture
def test_client(test_app) -> TestClient:
    """Тестовый клиент с правильным мокингом зависимостей."""
    return TestClient(test_app)


@pytest.fixture
def sample_merchandiser_list_data() -> list:
    """Образец данных списка мерчендайзеров."""
    return [
        {
            "guid": "12345678-1234-5678-1234-567812345678",
            "fio": "Новый Мерчендайзер",
            "phone": "+79001112233",
            "email": "ivan@example.com",
            "supplierId": "11508",
            "status": "active",
            "isActive": True,  # ← обязательно!
            "notAllRequiredFieldsAreFilledIn": False,  # ← обязательно!
        },
        {
            "guid": "87654321-4321-8765-4321-876543210987",
            "fio": "Новый Мерчендайзер",
            "phone": "+79004445566",
            "email": "maria@example.com",
            "supplierId": "11508",
            "status": "inactive",
            "isActive": False,
            "notAllRequiredFieldsAreFilledIn": True,
        },
    ]


@pytest.fixture
def sample_merchandiser_detail_data() -> dict:
    """Образец данных одного мерчендайзера (полная структура)."""
    return {
        "guid": "12345678-1234-5678-1234-567812345678",
        "fio": "Новый Мерчендайзер",
        "passportSeries": "1234",
        "passportNumber": "567890",
        "inn": "123456789012",
        "dateOfBirth": "1990-01-01",
        "medicalBookNumber": "MB123456",
        "email": "ivan@example.com",
        "phone": "+79001112233",
        "responsibleName": "Сидоров Сидор Сидорович",
        "responsiblePhone": "+79001110000",
        "responsibleEmail": "sidor@example.com",
        "stores": ["store-1", "store-2"],
        "supplierId": "11508",
        "status": "active",
        "isActive": True,
        "notAllRequiredFieldsAreFilledIn": False,
    }


@pytest.fixture
def sample_merchandiser_create_body() -> MerchandiserCreate:
    """Образец тела запроса для создания мерчендайзера."""
    return MerchandiserCreate(
        fio="Новый Мерчендайзер",
        phone="+79009998877",
        email="new@example.com",
        supplier_id="11508",
    )


@pytest.fixture
def sample_merchandiser_update_body() -> MerchandiserUpdate:
    """Образец тела запроса для обновления мерчендайзера."""
    return MerchandiserUpdate(
        fio="Обновлённый Мерчендайзер",
        phone="+79001110022",
        email="updated@example.com",
        supplier_id="11508",
        status="inactive",
        reason_for_deactivation="Уволен",
        comment_for_deactivation="По собственному желанию",
        delete_mark=False,
    )
