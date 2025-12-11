"""
Тестовые фикстуры для модуля аутсорсинга.
"""

from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.containers import OutsourcingContainer
from core.api.apps.outsourcing.schemas.body import (
    OutsourcingApplicationAddDayBody,
    OutsourcingApplicationAddRowBody,
    OutsourcingApplicationCompleteBody,
)
from core.api.apps.outsourcing.schemas.data import (
    OutsourcingApplicationsData,
    OutsourcingEmployeeStatus,
    OutsourcingEmployeeStatusData,
)
from core.api.apps.outsourcing.services.v1.services import OutsourcingEmployeeService, OutsourcingService
from core.srv.services.client1c_outsourcing_service import Client1cOutsourcingService
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


@pytest.fixture
def test_user() -> User:
    """Тестовый пользователь для тестов аутсорсинга."""
    return User(
        login="test_supplier",
        hashed_password="hashed_password",
        email="test@supplier.com",
        name="Test Supplier",
        services=["outsourcing"],
        suppliers=["11508"],
        current_supplier={"id": "11508", "name": "Test Supplier"},
        phone="+79001234567",
        not_use_phone=False,
        UUID="test-supplier-uuid",
    )


@pytest.fixture
def mock_client_1c() -> AsyncMock:
    """Мок клиента 1С для тестирования."""
    mock = AsyncMock(spec=AbstractClient1c)
    mock.get = AsyncMock()
    mock.post = AsyncMock()
    return mock


@pytest.fixture
def mock_client_1c_outsourcing() -> AsyncMock:
    """Мок специализированного клиента 1С для outsourcing эндпоинтов."""
    mock = AsyncMock(spec=Client1cOutsourcingService)
    mock.get = AsyncMock()
    mock.post = AsyncMock()
    mock.put = AsyncMock()
    mock.delete = AsyncMock()
    mock.patch = AsyncMock()
    mock.get_applications = AsyncMock()
    mock.get_application_day_employees = AsyncMock()
    mock.add_application_row = AsyncMock()
    mock.add_application_day = AsyncMock()
    mock.get_statistic = AsyncMock()
    mock.get_employees_work_type = AsyncMock()
    mock.complete_application = AsyncMock()
    return mock


@pytest.fixture
def mock_employee_service() -> AsyncMock:
    """Мок сервиса сотрудников для тестирования."""
    mock = AsyncMock(spec=OutsourcingEmployeeService)
    mock.employee_unreliable_statuses_by_guids = AsyncMock()
    mock.employee_unreliable_status = AsyncMock()
    mock.get_employees_work_time = AsyncMock()
    return mock


@pytest.fixture
def mock_outsourcing_service() -> AsyncMock:
    """Мок сервиса аутсорсинга для тестирования."""
    mock = AsyncMock(spec=OutsourcingService)
    mock.get_outsourcing_statistic = AsyncMock()
    mock.get_applications = AsyncMock()
    mock.get_application_day_employees = AsyncMock()
    mock.add_application_row = AsyncMock()
    mock.add_application_day = AsyncMock()
    mock.get_employees_work_type = AsyncMock()
    mock.add_application_complete = AsyncMock()
    return mock


@pytest.fixture
def test_container(mock_outsourcing_service, mock_employee_service) -> OutsourcingContainer:
    """Тестовый контейнер с замоканными сервисами."""
    container = OutsourcingContainer()
    # Переопределяем провайдеры моками
    container.outsourcing_service.override(mock_outsourcing_service)
    container.employee_service.override(mock_employee_service)
    return container


@pytest.fixture
def test_app(
    test_container, sample_statistic_data, sample_applications_data, sample_work_types_data, sample_employee_statuses
) -> FastAPI:
    """Тестовое FastAPI приложение с замоканными зависимостями."""
    app = FastAPI()

    # Настраиваем тестовый контейнер
    app.containers = {"outsourcing": test_container}

    # Мокаем зависимость get_user
    from core.srv.dependencies import get_user

    def override_get_user():
        return User(
            login="test_supplier",
            hashed_password="hashed_password",
            email="test@supplier.com",
            name="Test Supplier",
            services=["outsourcing"],
            suppliers=["11508"],
            current_supplier={"id": "11508", "name": "Test Supplier"},
            phone="+79001234567",
            not_use_phone=False,
            UUID="test-supplier-uuid",
        )

    # Настраиваем моки с тестовыми данными
    outsourcing_service = test_container.outsourcing_service()
    employee_service = test_container.employee_service()

    # Устанавливаем возвращаемые значения для моков
    outsourcing_service.get_outsourcing_statistic.return_value = sample_statistic_data
    from core.api.apps.outsourcing.schemas.data import (
        OutsourcingApplicationsData,
        OutsourcingApplicationsWithPagesData,
        OutsourcingPagesInfo,
    )

    # Создаем объект с пагинацией для роутеров
    applications = [OutsourcingApplicationsData.model_validate(app) for app in sample_applications_data]
    pages_info = OutsourcingPagesInfo(total=1, currentPage=1, pagesCount=1, hasNext=False, hasPrev=False, perPage=20)

    applications_with_pages = OutsourcingApplicationsWithPagesData(applications=applications, pagesInfo=pages_info)

    # ApplicationsSuccessResponseData.data expects OutsourcingApplicationsWithPagesData (single object, not list)
    outsourcing_service.get_applications.return_value = applications_with_pages
    outsourcing_service.get_applications_with_filters.return_value = applications_with_pages
    outsourcing_service.get_employees_work_type.return_value = sample_work_types_data
    outsourcing_service.add_application_row.return_value = True
    outsourcing_service.add_application_day.return_value = True
    outsourcing_service.add_application_complete.return_value = True
    outsourcing_service.get_application_day_employees.return_value = []

    employee_service.employee_unreliable_status.return_value = sample_employee_statuses["employee-guid-1"]
    employee_service.get_employees_work_time.return_value = []

    # Импортируем и подключаем роутер после настройки контейнера
    from core.api.apps.outsourcing.routers.outsourcing import v1_0

    app.include_router(v1_0, prefix="/api/v1.0/outsourcing")

    # Переопределяем зависимости
    app.dependency_overrides[get_user] = override_get_user

    # Подключаем контейнер
    test_container.wire(packages=["core.api.apps.outsourcing.routers"])

    return app


@pytest.fixture
def test_client(test_app) -> TestClient:
    """Тестовый клиент с правильным мокингом внедрения зависимостей."""
    return TestClient(test_app)


@pytest.fixture
def sample_applications_data() -> list:
    """Образец данных заявок для тестирования."""
    return [
        {
            "id": None,
            "shop": {"id": "1", "value": "Тестовый магазин 1"},
            "direction": {"id": "1", "value": "Test Direction"},
            "typeWork": {"id": "1", "value": "Test Work Type"},
            "guidStringTask": "test-guid-string-task-1",
            "outsourcingApplication": [
                {
                    "id": None,
                    "date": "2023-12-01",
                    "timeStart": "09:00:00",
                    "timeEnd": "18:00:00",
                    "comment": "Test comment",
                    "countFact": 1,
                    "countPlan": 2,
                    "guidTask": "test-guid-task-1",
                    "guidStringTask": "test-guid-string-task-1",
                    "gender": "Любой",
                    "guidEmployee": "test-employee-guid-1",
                    "employee": "Test Employee 1",
                    "changePlan": False,
                }
            ],
        }
    ]


@pytest.fixture
def sample_applications_with_pages_data(sample_applications_data) -> dict:
    """Образец полного ответа с заявками и информацией о пагинации."""
    from core.api.apps.outsourcing.schemas.data import OutsourcingApplicationsWithPagesData, OutsourcingPagesInfo

    pages_info = OutsourcingPagesInfo(total=10, currentPage=1, pagesCount=2, hasNext=True, hasPrev=False, perPage=5)

    return OutsourcingApplicationsWithPagesData(
        applications=[OutsourcingApplicationsData.model_validate(app) for app in sample_applications_data],
        pagesInfo=pages_info,
    )


@pytest.fixture
def sample_employee_statuses() -> dict:
    """Образец статусов сотрудников для тестирования."""
    return {
        "employee-guid-1": OutsourcingEmployeeStatusData(
            id="1",
            guid_unreliable="unreliable-guid-1",
            employee="Test Employee 1",
            status=OutsourcingEmployeeStatus.VERIFICATION_PASSED,
            rejection_reason=None,
            reason_for_revision=None,
        ),
        "employee-guid-2": OutsourcingEmployeeStatusData(
            id="2",
            guid_unreliable="unreliable-guid-2",
            employee="Тестовый сотрудник 2",
            status=OutsourcingEmployeeStatus.REJECTION,
            rejection_reason="Security concerns",
            reason_for_revision=None,
        ),
    }


@pytest.fixture
def sample_work_types_data() -> list:
    """Образец данных типов работ для тестирования."""
    return [
        {"id": None, "guid": "work-type-1", "value": "Stocking"},
        {"id": None, "guid": "work-type-2", "value": "Cleaning"},
    ]


@pytest.fixture
def sample_statistic_data() -> dict:
    """Образец статистических данных для тестирования."""
    return {"id": None, "creating": 5, "toBeAgreed": 3}


@pytest.fixture
def sample_application_add_row_body() -> OutsourcingApplicationAddRowBody:
    """Образец тела запроса добавления строки заявки для тестирования."""
    from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationAddRow

    return OutsourcingApplicationAddRowBody(
        typeWork="work-type-1",
        direction="direction-1",
        store="store-1",
        guidStringTask="guid-string-task-1",
        employees=[
            OutsourcingApplicationAddRow(
                employee="employee-guid-1",
                dateFrom="2023-12-01",
                dateTo="2023-12-01",
                guidStringTask="guid-string-task-1",
                deleted=False,
            )
        ],
    )


@pytest.fixture
def sample_application_add_day_body() -> OutsourcingApplicationAddDayBody:
    """Образец тела запроса добавления дня заявки для тестирования."""
    from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationAddDay

    return OutsourcingApplicationAddDayBody(
        typeWork="work-type-1",
        direction="direction-1",
        store="store-1",
        date="2023-12-01",
        guidStringTask="guid-string-task-1",
        employees=[
            OutsourcingApplicationAddDay(
                employeeGuid="employee-guid-1",
                timeStart="09:00:00",
                timeEnd="18:00:00",
                guidStringTask="guid-string-task-1",
            )
        ],
    )


@pytest.fixture
def sample_application_complete_body() -> OutsourcingApplicationCompleteBody:
    """Образец тела запроса завершения заявки для тестирования."""
    return OutsourcingApplicationCompleteBody(
        dateFrom="2023-12-01",
        store="store-1",
        userLogin="test@supplier.com",
        dateTo="2023-12-31",
    )
