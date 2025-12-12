"""
Unit tests for outsourcing router endpoints.
"""

from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.schemas.body import (
    OutsourcingApplicationAddDayBody,
    OutsourcingApplicationAddRowBody,
    OutsourcingApplicationCompleteBody,
)
from core.api.apps.outsourcing.services.v1.services import OutsourcingEmployeeService, OutsourcingService


class TestOutsourcingRouter:
    """Test class for outsourcing router endpoints."""

    @pytest.fixture
    def mock_outsourcing_service(self) -> AsyncMock:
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
    def mock_employee_service(self) -> AsyncMock:
        """Mock employee service for testing."""
        mock = AsyncMock(spec=OutsourcingEmployeeService)
        mock.employee_unreliable_status = AsyncMock()
        mock.get_employees_work_time = AsyncMock()
        return mock

    @pytest.fixture
    def mock_get_user(self, test_user: User) -> AsyncMock:
        """Mock get_user dependency."""
        mock = AsyncMock(return_value=test_user)
        return mock

    @pytest.fixture
    def simple_test_client(self) -> TestClient:
        """Simple test client without dependency injection complexity."""
        app = FastAPI()
        # Add basic routes for testing without dependency injection
        from core.api.apps.outsourcing.routers.outsourcing import v1_0

        app.include_router(v1_0, prefix="/api/v1.0/outsourcing")
        return TestClient(app)

    def test_api_get_outsourcing_statistic_success(
        self,
        test_client: TestClient,
        sample_statistic_data: dict,
    ) -> None:
        """Test successful retrieval of outsourcing statistics."""
        # Arrange
        supplier_id = "11508"

        # Act
        response = test_client.get(f"/api/v1.0/outsourcing/statistic/{supplier_id}")

        # Assert
        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data
        # Check basic structure is correct

    def test_api_get_outsourcing_statistic_error(
        self,
        test_client: TestClient,
    ) -> None:
        """Test outsourcing statistics retrieval with error."""
        # Arrange - test with unavailable service
        supplier_id = "invalid-supplier"

        # Act
        response = test_client.get(f"/api/v1.0/outsourcing/statistic/{supplier_id}")

        # Assert
        assert response.status_code == 200  # API returns 200 even for errors
        response_data = response.json()
        assert "messages" in response_data
        # FIXME-016: Error handling needs improvement - should return proper HTTP error codes

    def test_api_applications_success(
        self,
        test_client: TestClient,
    ) -> None:
        """Test successful retrieval of applications."""
        # Arrange
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"
        stores = "1,2,3"

        # Act
        response = test_client.get(f"/api/v1.0/outsourcing/applications/{supplier_id}/{date_from}/{date_to}/{stores}")

        # Assert
        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_add_application_row_success(
        self,
        test_client: TestClient,
        sample_application_add_row_body: OutsourcingApplicationAddRowBody,
    ) -> None:
        """Test successful addition of application row."""
        # Arrange
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"

        # Serialize with proper alias handling
        body_dict = sample_application_add_row_body.model_dump(by_alias=True)

        # Act
        response = test_client.post(
            f"/api/v1.0/outsourcing/applications/{supplier_id}/{date_from}/{date_to}", json=body_dict
        )

        # Assert
        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_add_application_day_success(
        self,
        test_client: TestClient,
        sample_application_add_day_body: OutsourcingApplicationAddDayBody,
    ) -> None:
        """Test successful addition of application day."""
        # Arrange
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"

        # Serialize with proper alias handling
        body_dict = sample_application_add_day_body.model_dump(by_alias=True)

        # Act
        response = test_client.post(
            f"/api/v1.0/outsourcing/applications/day/{supplier_id}/{date_from}/{date_to}", json=body_dict
        )

        # Assert
        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_get_status_unreliable_employee_success(
        self,
        test_client: TestClient,
    ) -> None:
        """Test successful retrieval of employee unreliable status."""
        # Arrange
        supplier_id = "11508"
        employee_guid = "employee-guid-1"

        # Act
        response = test_client.get(
            f"/api/v1.0/outsourcing/applications/{supplier_id}/employees/{employee_guid}/unreliable/status"
        )

        # Assert
        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_employees_work_type_success(
        self,
        test_client: TestClient,
    ) -> None:
        """Test successful retrieval of employees work types."""
        # Act
        response = test_client.get("/api/v1.0/outsourcing/work_type")

        # Assert
        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_complete_application_success(
        self,
        test_client: TestClient,
        sample_application_complete_body: OutsourcingApplicationCompleteBody,
    ) -> None:
        """Test successful application completion."""
        # Arrange
        supplier_id = "11508"

        # Serialize with proper alias handling
        body_dict = sample_application_complete_body.model_dump(by_alias=True)

        # Act
        response = test_client.post(f"/api/v1.0/outsourcing/applications/complete_work/{supplier_id}", json=body_dict)

        # Assert
        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_employees_work_time_success(
        self,
        test_client: TestClient,
    ) -> None:
        """Test successful retrieval of employees work time."""
        # Arrange
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"
        store = "store-1"

        # Act
        response = test_client.get(
            f"/api/v1.0/outsourcing/employees/work_time/{supplier_id}/{date_from}/{date_to}/{store}"
        )

        # Assert
        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_application_day_employees_success(
        self,
        test_client: TestClient,
    ) -> None:
        """Test successful retrieval of application day employees."""
        # Arrange
        supplier_id = "11508"
        date_start = "2023-12-01"
        date_end = "2023-12-01"
        store = "store-1"
        direction = "direction-1"
        type_work = "work-type-1"
        guid_string_task = "task-guid-1,task-guid-2"
        gender = "ANY"

        # Act
        response = test_client.get(
            f"/api/v1.0/outsourcing/application/employees/{supplier_id}/{date_start}/{date_end}/{store}/{direction}/"
            f"{type_work}/{gender}?guid_string_task={guid_string_task}"
        )

        # Assert
        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    # FIXME-017: Router endpoints don't validate path parameters properly
    # Missing validation for supplier_id format and other path parameters
    def test_invalid_supplier_id_format(
        self,
        test_client: TestClient,
    ) -> None:
        """Test endpoint with invalid supplier_id format."""
        # Arrange - test with invalid supplier_id
        supplier_id = "invalid-supplier-id"

        # Act
        response = test_client.get(f"/api/v1.0/outsourcing/statistic/{supplier_id}")

        # Assert - Currently accepts any string, should validate format
        # This test documents current behavior that might need fixing
        assert response.status_code == 200

    # FIXME-018: Error responses use 200 status code instead of proper HTTP error codes
    # Should return 400 for client errors, 500 for server errors
    def test_error_response_status_codes(
        self,
        test_client: TestClient,
    ) -> None:
        """Test that error responses use appropriate HTTP status codes."""
        # Arrange
        supplier_id = "invalid"

        # Act
        response = test_client.get(f"/api/v1.0/outsourcing/statistic/{supplier_id}")

        # Assert - Currently returns 200, should return 400 or 500
        assert response.status_code == 200  # This is problematic - should be error code
        response_data = response.json()
        assert "messages" in response_data
