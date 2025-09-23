"""Конфигурация pytest и фикстуры для тестов scheduledelivery."""

from typing import Any, Dict
from unittest.mock import AsyncMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from core.api.apps.auth.models import User
from core.api.apps.scheduledelivery.containers import ScheduleDeliveryContainer
from core.api.apps.scheduledelivery.service_v1 import (
    ApplicationService,
    CommonService,
    ConditionService,
    ScheduleService,
)


@pytest.fixture
def test_user() -> User:
    """Тестовый пользователь для тестов scheduledelivery."""
    return User(
        login="test_supplier",
        hashed_password="hashed_password",
        email="test@supplier.com",
        name="Test Supplier",
        services=["scheduledelivery"],
        suppliers=["SUP001"],
        current_supplier={"id": "SUP001", "name": "Test Supplier"},
        phone="+79001234567",
        not_use_phone=False,
        UUID="test-supplier-uuid",
    )


@pytest.fixture
def mock_client_1c() -> AsyncMock:
    """Мок клиента 1С для тестирования."""
    mock = AsyncMock()
    mock.get = AsyncMock()
    mock.post = AsyncMock()
    return mock


@pytest.fixture
def mock_mongodb_engine() -> AsyncMock:
    """Мок MongoDB engine для тестирования."""
    engine = AsyncMock()
    engine.find = AsyncMock(return_value=[])
    engine.find_one = AsyncMock(return_value=None)
    engine.save = AsyncMock()
    engine.save_all = AsyncMock()
    engine.delete = AsyncMock()
    return engine


@pytest.fixture
def mock_common_service() -> AsyncMock:
    """Мок сервиса общих функций."""
    mock = AsyncMock(spec=CommonService)
    mock.get_schedule_delivery_settings = AsyncMock()
    mock.put_schedule_delivery_settings = AsyncMock()
    return mock


@pytest.fixture
def mock_schedule_service() -> AsyncMock:
    """Мок сервиса расписания."""
    mock = AsyncMock(spec=ScheduleService)
    mock.get_schedule_delivery = AsyncMock()
    mock.get_excel_schedule_delivery = AsyncMock()
    return mock


@pytest.fixture
def mock_condition_service() -> AsyncMock:
    """Мок сервиса условий."""
    mock = AsyncMock(spec=ConditionService)
    mock.get_schedule_delivery_conditions = AsyncMock()
    return mock


@pytest.fixture
def mock_application_service() -> AsyncMock:
    """Мок сервиса заявок."""
    mock = AsyncMock(spec=ApplicationService)
    mock.application_add = AsyncMock()
    mock.application_send = AsyncMock()
    mock.application_change_approval = AsyncMock()
    return mock


@pytest.fixture
def test_container(
    mock_common_service,
    mock_schedule_service,
    mock_condition_service,
    mock_application_service,
    mock_client_1c,
) -> ScheduleDeliveryContainer:
    """Тестовый контейнер с замоканными сервисами."""
    container = ScheduleDeliveryContainer()

    # Переопределяем провайдеры моками
    container.common_service.override(mock_common_service)
    container.schedule_service.override(mock_schedule_service)
    container.condition_service.override(mock_condition_service)
    container.application_service.override(mock_application_service)

    return container


@pytest.fixture
def test_app(test_container, test_user) -> FastAPI:
    """Тестовое FastAPI приложение с замоканными зависимостями."""
    app = FastAPI()

    # Настраиваем тестовый контейнер
    app.containers = {"scheduledelivery": test_container}

    # Мокаем зависимость get_user
    from core.srv.dependencies import get_user

    def override_get_user():
        return test_user

    # Переопределяем зависимости
    app.dependency_overrides[get_user] = override_get_user

    # Импортируем и подключаем роутер после настройки контейнера
    from core.api.apps.scheduledelivery.routes import v1_0

    app.include_router(v1_0, prefix="/api/v1.0/scheduledelivery")

    # Подключаем контейнер
    test_container.wire(packages=["core.api.apps.scheduledelivery.routes"])

    return app


@pytest.fixture
def test_client(test_app) -> TestClient:
    """Тестовый клиент с правильным мокингом внедрения зависимостей."""
    return TestClient(test_app)


@pytest.fixture
def sample_product_order_days() -> list:
    """Пример данных дней заказа продукции."""
    return [{"day": "Пн", "orderDays": "1"}, {"day": "Чт", "orderDays": "1"}]


@pytest.fixture
def sample_schedule_delivery_application_data() -> Dict[str, Any]:
    """Пример данных заявки на доставку по расписанию."""
    return {
        "storeList": "1,2,3",
        "waresGroups": "10,20,30",
        "producers": "100,200,300",
        "tempMode": "1",
        "periodicity": 2,
        "weekendsOrder": "Сб,Вс",
        "timeOrder": "12:00",
        "sending": "email",
        "dateFrom": "2024-01-01",
        "dateTo": "2024-12-31",
        "comment": "Test comment",
        "deliveryDays": [{"day": "Пн", "orderDays": "1"}],
        "deliveryDaysLine": "Пн",
        "nearestDelivery": "2024-01-15",
        "productOrderDays": [{"day": "Пн", "orderDays": "1"}, {"day": "Чт", "orderDays": "1"}],
    }


@pytest.fixture
def sample_schedule_delivery_application_body() -> Dict[str, Any]:
    """Пример полного тела заявки."""
    app_data = {
        "storeList": "1,2,3",
        "waresGroups": "10,20,30",
        "producers": "100,200,300",
        "tempMode": "1",
        "periodicity": 2,
        "weekendsOrder": "Сб,Вс",
        "timeOrder": "12:00",
        "sending": "email",
        "dateFrom": "2024-01-01",
        "dateTo": "2024-12-31",
        "comment": "Test comment",
        "deliveryDays": [{"day": "Пн", "orderDays": "1"}],
        "deliveryDaysLine": "Пн",
        "nearestDelivery": "2024-01-15",
        "productOrderDays": [{"day": "Пн", "orderDays": "1"}, {"day": "Чт", "orderDays": "1"}],
    }

    return {
        "oldData": app_data,
        "newData": app_data,
        "supplierCode": "SUP001",
        "sdApplicationId": "APP001",
        "userUuid": "user-uuid-123",
        "email": "test@example.com",
        "phone": "+7-900-123-45-67",
        "isTemporarySchedule": False,
        "needSend": False,
    }


@pytest.fixture(autouse=True)
def mock_external_services():
    """Автоматическое мокирование внешних сервисов."""
    with patch("core.srv.db.mongodb.engine") as mock_engine:
        with patch("core.srv.func.http_client.AsyncBaseApi") as mock_http:
            # Настраиваем моки
            mock_engine.find = AsyncMock(return_value=[])
            mock_engine.find_one = AsyncMock(return_value=None)
            mock_engine.save = AsyncMock()

            mock_http.return_value.get = AsyncMock(
                return_value={"status_code": 200, "body": {"data": [], "error": False}}
            )
            mock_http.return_value.post = AsyncMock(
                return_value={"status_code": 200, "body": {"data": "test-uuid", "error": False}}
            )

            yield
