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
from core.api.apps.merchandising.schemas.schedule.body import ScheduleCreate, ScheduleUpdate
from core.api.apps.merchandising.schemas.schedule.data import TemplateCreate as TemplateCreateSchema
from core.api.apps.merchandising.schemas.schedule.data import TemplateUpdate as TemplateUpdateSchema
from core.api.apps.merchandising.schemas.schedule.data import TemplateWorkScheduleItem
from core.api.apps.merchandising.services.v1.schedule import MerchandiserScheduleService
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
        suppliers=[{"id": "11508"}, {"id": "4542"}],  # legacy field
        current_supplier={"id": "11508", "name": "Test Supplier"},  # legacy field
        customers=[],  # new field for Customer references
        current_customer=None,  # new field for current Customer reference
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
def mock_schedule_service() -> AsyncMock:
    """Мок сервиса графиков мерчендайзеров для тестирования."""
    mock = AsyncMock(spec=MerchandiserScheduleService)
    mock.get_schedules_list = AsyncMock()
    mock.create_schedule = AsyncMock()
    mock.get_schedule = AsyncMock()
    mock.update_schedule = AsyncMock()
    mock.get_schedule_templates_list = AsyncMock()
    mock.create_schedule_template = AsyncMock()
    mock.get_schedule_template = AsyncMock()
    mock.update_schedule_template = AsyncMock()
    return mock


@pytest.fixture
def test_container(mock_merchandiser_service, mock_schedule_service) -> MerchandisingContainer:
    """Тестовый контейнер с замоканными сервисами."""
    container = MerchandisingContainer()
    container.merchandiser_employee_service.override(mock_merchandiser_service)
    container.merchandisers_schedule_service.override(mock_schedule_service)
    return container


@pytest.fixture
def test_app(
    test_container,
    test_user,
    sample_merchandiser_list_data,
    sample_merchandiser_detail_data,
    sample_schedule_list_data,
    sample_schedule_detail_data,
    sample_template_list_data,
    sample_template_detail_data,
    sample_template_create_data,
    sample_template_update_data,
) -> FastAPI:
    """Тестовое FastAPI приложение с замоканными зависимостями для мерчендайзинга."""
    app = FastAPI()

    app.containers = {"merchandising": test_container}

    def override_get_user():
        return test_user

    # Настройка моков merchandiser-сервиса
    merch_service = test_container.merchandiser_employee_service()
    merch_service.get_merchandisers_list.return_value = (
        sample_merchandiser_list_data,
        len(sample_merchandiser_list_data),
    )
    merch_service.create_merchandiser.return_value = sample_merchandiser_detail_data
    merch_service.get_merchandiser_details.return_value = sample_merchandiser_detail_data
    merch_service.update_merchandiser.return_value = sample_merchandiser_detail_data
    merch_service.get_merchandiser_photo.return_value = {"photo": "image/jpeg;base64,/9j/4AAQSkZJRgABAQE..."}

    # Настройка моков schedule-сервиса
    sched_service = test_container.merchandisers_schedule_service()
    sched_service.get_schedules_list.return_value = (
        sample_schedule_list_data,
        len(sample_schedule_list_data),
    )
    sched_service.create_schedule.return_value = sample_schedule_detail_data  # ← строка!
    sched_service.get_schedule.return_value = sample_schedule_detail_data
    sched_service.update_schedule.return_value = sample_schedule_detail_data

    sched_service.get_schedule_templates_list.return_value = sample_template_list_data
    sched_service.create_schedule_template.return_value = sample_template_create_data
    sched_service.get_schedule_template.return_value = sample_template_detail_data
    sched_service.update_schedule_template.return_value = sample_template_update_data

    # Подключение роутеров
    from core.api.apps.merchandising.routers.employee import v1_0 as merch_router
    from core.api.apps.merchandising.routers.report import v1_0 as report_router
    from core.api.apps.merchandising.routers.schedule import v1_0 as schedule_router

    app.include_router(merch_router, prefix="/api/v1.0")
    app.include_router(schedule_router, prefix="/api/v1.0")
    app.include_router(report_router, prefix="/api/v1.0")

    app.dependency_overrides[get_user] = override_get_user

    test_container.wire(
        modules=[
            "core.api.apps.merchandising.routers.employee",
            "core.api.apps.merchandising.routers.schedule",
            "core.api.apps.merchandising.routers.report",
        ]
    )

    return app


@pytest.fixture
def test_client(test_app) -> TestClient:
    return TestClient(test_app)


# === Фикстуры мерчендайзеров (без изменений) ===


@pytest.fixture
def sample_merchandiser_list_data() -> list:
    return [
        {
            "guid": "12345678-1234-5678-1234-567812345678",
            "fio": "Новый Мерчендайзер",
            "phone": "+79001112233",
            "email": "ivan@example.com",
            "supplierId": "11508",
            "status": "active",
            "isActive": True,
            "notAllRequiredFieldsAreFilledIn": False,
        },
    ]


@pytest.fixture
def sample_merchandiser_detail_data() -> dict:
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
    return MerchandiserCreate(
        fio="Новый Мерчендайзер",
        phone="+79009998877",
        email="new@example.com",
        supplier_id="11508",
    )


@pytest.fixture
def sample_merchandiser_update_body() -> MerchandiserUpdate:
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


# === Фикстуры для графиков и шаблонов ===


@pytest.fixture
def sample_schedule_list_data() -> list:
    return [
        {
            "guid": "sched-12345",
            "period": "2025-10-01/2025-10-31",
            "status": "active",
            "comment": "График октября",
            "number": "SCH-001",
            "performance": "100%",
            "date": "2025-10-01",
            "responsible": "Иванов И.И.",
        }
    ]


@pytest.fixture
def sample_schedule_detail_data() -> dict:
    return {
        "guid": "sched-12345",
        "status": "active",
        "comment": "График октября",
        "period": "2025-10-01/2025-10-31",
        "workingHours": [
            {
                "guid": "wh-001",
                "merchandiser": "12345678-1234-5678-1234-567812345678",
                "merchandiserName": "Новый Мерчендайзер",
                "store": "store-1",
                "storeName": "Магазин 1",
                "storeAddress": "ул. Ленина, 1",
                "schedule": [
                    {"dayNumber": 1, "start": "09:00", "end": "18:00"},
                ],
                "responsible": {
                    "name": "Сидоров Сидор Сидорович",
                    "phone": "+79001110000",
                    "email": "sidor@example.com",
                },
            }
        ],
        "productGroups": [{"productGroup": "PG-001", "name": "Молочка", "guids": ["p1"]}],
        "supplierId": "11508",
        "fillWithAllMerchandisers": False,
        "number": "SCH-001",
        "performance": "100%",
        "date": "2025-10-01",
        "responsible": "Иванов И.И.",
    }


@pytest.fixture
def sample_template_list_data() -> list:
    return [
        {
            "guid": "12345678-1234-5678-1234-567812345678",
            "code": "TPL-001",
            "name": "Еженедельный график",
            "fillingMethod": "ПоНеделям",
        }
    ]


@pytest.fixture
def sample_template_create_data() -> dict:
    return {
        "guid": "12345678-1234-5678-1234-567812345678",
        "workSchedule": [
            {"start": "08:00", "end": "17:00"},
            {"start": "08:00", "end": "17:00"},
            {"start": "08:00", "end": "17:00"},
            {"start": "08:00", "end": "17:00"},
            {"start": "08:00", "end": "17:00"},
        ],
    }


@pytest.fixture
def sample_template_update_data() -> dict:
    return {
        "workSchedule": [
            {"start": "08:00", "end": "17:00"},
            {"start": "08:00", "end": "17:00"},
            {"start": "08:00", "end": "17:00"},
            {"start": "08:00", "end": "17:00"},
            {"start": "08:00", "end": "17:00"},
        ],
    }


@pytest.fixture
def sample_template_detail_data() -> dict:
    return {
        "guid": "12345678-1234-5678-1234-567812345678",
        "code": "TPL-001",
        "name": "Еженедельный график",
        "fillingMethod": "ПоНеделям",
        "workSchedule": [
            {"start": "09:00", "end": "18:00"},
            {"start": "09:00", "end": "18:00"},
            {"start": "09:00", "end": "18:00"},
            {"start": "09:00", "end": "18:00"},
            {"start": "09:00", "end": "18:00"},
            {"start": "10:00", "end": "15:00"},
            {"start": "10:00", "end": "15:00"},
        ],
    }


@pytest.fixture
def sample_schedule_create_body() -> ScheduleCreate:
    return ScheduleCreate(
        supplierId="11508",
        period="2025-10-01/2025-10-31",
        comment="Тестовый график",
        working_hours=[],
        product_groups=[],
        fill_with_all_merchandisers=False,
    )


@pytest.fixture
def sample_schedule_update_body() -> ScheduleUpdate:
    return ScheduleUpdate(
        supplier_id="11508",
        period="2025-10-01/2025-10-31",
        comment="Обновлённый график",
        working_hours=[],
        product_groups=[],
        fill_with_all_merchandisers=True,
    )


@pytest.fixture
def sample_template_create_body() -> TemplateCreateSchema:
    return TemplateCreateSchema(
        supplierId="11508",
        name="Новый шаблон",
        fillingMethod="ПоНеделям",
        workSchedule=[
            TemplateWorkScheduleItem(start="08:00", end="17:00"),
            TemplateWorkScheduleItem(start="08:00", end="17:00"),
            TemplateWorkScheduleItem(start="08:00", end="17:00"),
            TemplateWorkScheduleItem(start="08:00", end="17:00"),
            TemplateWorkScheduleItem(start="08:00", end="17:00"),
        ],
    )


@pytest.fixture
def sample_template_update_body() -> TemplateUpdateSchema:
    return TemplateUpdateSchema(
        supplierId="11508",
        name="Обновлённый шаблон",
        fillingMethod="ПоЦикламПроизвольнойДлины",
        guid="12345678-1234-5678-1234-567812345678",
        delete_mark=False,
        workSchedule=[
            TemplateWorkScheduleItem(start="10:00", end="19:00"),
            TemplateWorkScheduleItem(start="10:00", end="19:00"),
            TemplateWorkScheduleItem(start="10:00", end="19:00"),
        ],
    )
