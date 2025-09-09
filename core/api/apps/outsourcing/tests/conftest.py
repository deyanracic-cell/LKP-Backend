"""
Test fixtures for outsourcing module.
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
from core.api.apps.outsourcing.schemas.data import OutsourcingEmployeeStatus, OutsourcingEmployeeStatusData
from core.api.apps.outsourcing.services.v1.services import OutsourcingEmployeeService, OutsourcingService
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


@pytest.fixture
def test_user() -> User:
    """Test user fixture for outsourcing tests."""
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
    """Mock 1C client for testing."""
    mock = AsyncMock(spec=AbstractClient1c)
    mock.get = AsyncMock()
    mock.post = AsyncMock()
    return mock


@pytest.fixture
def mock_employee_service() -> AsyncMock:
    """Mock employee service for testing."""
    mock = AsyncMock(spec=OutsourcingEmployeeService)
    mock.employee_unreliable_statuses_by_guids = AsyncMock()
    mock.employee_unreliable_status = AsyncMock()
    mock.get_employees_work_time = AsyncMock()
    return mock


@pytest.fixture
def mock_outsourcing_service() -> AsyncMock:
    """Mock outsourcing service for testing."""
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
    """Test container with mocked services."""
    container = OutsourcingContainer()
    # Override providers with mocks
    container.outsourcing_service.override(mock_outsourcing_service)
    container.employee_service.override(mock_employee_service)
    return container


@pytest.fixture
def test_app(
    test_container, sample_statistic_data, sample_applications_data, sample_work_types_data, sample_employee_statuses
) -> FastAPI:
    """Test FastAPI application with mocked dependencies."""
    app = FastAPI()

    # Set up the test container
    app.containers = {"outsourcing": test_container}

    # Mock get_user dependency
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

    # Configure mocks with test data
    outsourcing_service = test_container.outsourcing_service()
    employee_service = test_container.employee_service()

    # Set up return values for mocks
    outsourcing_service.get_outsourcing_statistic.return_value = sample_statistic_data
    outsourcing_service.get_applications.return_value = sample_applications_data
    outsourcing_service.get_employees_work_type.return_value = sample_work_types_data
    outsourcing_service.add_application_row.return_value = True
    outsourcing_service.add_application_day.return_value = True
    outsourcing_service.add_application_complete.return_value = True
    outsourcing_service.get_application_day_employees.return_value = []

    employee_service.employee_unreliable_status.return_value = sample_employee_statuses["employee-guid-1"]
    employee_service.get_employees_work_time.return_value = []

    # Import and include router after container setup
    from core.api.apps.outsourcing.routers.outsourcing import v1_0

    app.include_router(v1_0, prefix="/api/v1.0/outsourcing")

    # Override dependencies
    app.dependency_overrides[get_user] = override_get_user

    # Wire the container
    test_container.wire(packages=["core.api.apps.outsourcing.routers"])

    return app


@pytest.fixture
def test_client(test_app) -> TestClient:
    """Test client with proper dependency injection mocking."""
    return TestClient(test_app)


@pytest.fixture
def sample_applications_data() -> list:
    """Sample applications data for testing."""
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
                    "gender": "ANY",
                    "guidEmployee": "test-employee-guid-1",
                    "employee": "Test Employee 1",
                    "changePlan": False,
                }
            ],
        }
    ]


@pytest.fixture
def sample_employee_statuses() -> dict:
    """Sample employee statuses for testing."""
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
    """Sample work types data for testing."""
    return [
        {"id": None, "guid": "work-type-1", "value": "Stocking"},
        {"id": None, "guid": "work-type-2", "value": "Cleaning"},
    ]


@pytest.fixture
def sample_statistic_data() -> dict:
    """Sample statistic data for testing."""
    return {"id": None, "creating": 5, "toBeAgreed": 3}


@pytest.fixture
def sample_application_add_row_body() -> OutsourcingApplicationAddRowBody:
    """Sample application add row body for testing."""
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
    """Sample application add day body for testing."""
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
    """Sample application complete body for testing."""
    return OutsourcingApplicationCompleteBody(
        dateFrom="2023-12-01",
        store="store-1",
        userLogin="test@supplier.com",
        dateTo="2023-12-31",
    )
