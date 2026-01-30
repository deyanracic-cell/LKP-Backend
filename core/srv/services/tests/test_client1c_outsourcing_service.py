"""Unit tests for Client1cOutsourcingService."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from core.srv.func.http_client import AbstractAsyncHTTP
from core.srv.messages_log import AbstractLogger
from core.srv.services.client1c_lkp_api.outsourcing import Client1cOutsourcingService
from core.srv.services.client_1c.services.client_1c import MethodResult


@pytest.fixture
def mock_api_client() -> AbstractAsyncHTTP:
    """Create mock API client."""
    mock = MagicMock(spec=AbstractAsyncHTTP)
    mock.get = AsyncMock()
    mock.post = AsyncMock()
    mock.put = AsyncMock()
    mock.delete = AsyncMock()
    mock.patch = AsyncMock()
    return mock


@pytest.fixture
def mock_logger() -> AbstractLogger:
    """Create mock logger."""
    mock = MagicMock(spec=AbstractLogger)
    mock.info = MagicMock()
    mock.error = MagicMock()
    return mock


@pytest.fixture
def outsourcing_service(
    mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger
) -> Client1cOutsourcingService:
    """Create Client1cOutsourcingService instance."""
    return Client1cOutsourcingService(
        authorization="Basic test_auth",
        api_client=mock_api_client,
        logger_instance=mock_logger,
        base_url="https://test.example.com/api",
    )


class TestClient1cOutsourcingService:
    """Test Client1cOutsourcingService methods."""

    @pytest.mark.asyncio
    async def test_get_applications_success(
        self, outsourcing_service: Client1cOutsourcingService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_applications returns applications list."""
        mock_api_client.post.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "app1", "status": "pending"}]},
        }

        data = {"date_from": "2024-01-01", "date_to": "2024-01-31"}
        result = await outsourcing_service.get_applications("sup123", data, {"page": 1})

        mock_api_client.post.assert_called_once()
        assert result == {"data": [{"id": "app1", "status": "pending"}]}

    @pytest.mark.asyncio
    async def test_get_application_day_employees_success(
        self, outsourcing_service: Client1cOutsourcingService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_application_day_employees returns employees list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "emp1", "name": "Employee 1"}]},
        }

        result = await outsourcing_service.get_application_day_employees("sup123", {"date": "2024-01-15"})

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "emp1", "name": "Employee 1"}]}

    @pytest.mark.asyncio
    async def test_add_application_row_success(
        self, outsourcing_service: Client1cOutsourcingService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test add_application_row adds new row to application."""
        mock_api_client.post.return_value = {
            "status_code": 200,
            "body": {"data": {"id": "row1", "created": True}},
        }

        data = {"employee_id": "emp1", "hours": 8}
        result = await outsourcing_service.add_application_row("sup123", data, None)

        mock_api_client.post.assert_called_once()
        assert result == {"data": {"id": "row1", "created": True}}

    @pytest.mark.asyncio
    async def test_add_application_day_success(
        self, outsourcing_service: Client1cOutsourcingService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test add_application_day creates new day application."""
        mock_api_client.post.return_value = {
            "status_code": 200,
            "body": {"data": {"id": "day1", "date": "2024-01-15"}},
        }

        data = {"date": "2024-01-15", "employees": ["emp1", "emp2"]}
        result = await outsourcing_service.add_application_day("sup123", data)

        mock_api_client.post.assert_called_once()
        assert result == {"data": {"id": "day1", "date": "2024-01-15"}}

    @pytest.mark.asyncio
    async def test_get_statistic_success(
        self, outsourcing_service: Client1cOutsourcingService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_statistic returns outsourcing statistics."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": {"total_hours": 160, "total_employees": 10}},
        }

        result = await outsourcing_service.get_statistic("sup123")

        mock_api_client.get.assert_called_once()
        assert result == {"data": {"total_hours": 160, "total_employees": 10}}

    @pytest.mark.asyncio
    async def test_get_employees_work_type_success(
        self, outsourcing_service: Client1cOutsourcingService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_employees_work_type returns work types list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "wt1", "name": "Type 1"}]},
        }

        result = await outsourcing_service.get_employees_work_type()

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "wt1", "name": "Type 1"}]}

    @pytest.mark.asyncio
    async def test_complete_application_success(
        self, outsourcing_service: Client1cOutsourcingService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test complete_application marks application as completed."""
        mock_api_client.post.return_value = {
            "status_code": 200,
            "body": {"data": {"status": "completed"}},
        }

        data = {"application_id": "app1", "completion_date": "2024-01-31"}
        result = await outsourcing_service.complete_application("sup123", data)

        mock_api_client.post.assert_called_once()
        assert result == {"data": {"status": "completed"}}

    def test_build_url_without_prefix(self, outsourcing_service: Client1cOutsourcingService) -> None:
        """Test _build_url adds outsourcing/ prefix when missing."""
        url = outsourcing_service._build_url("applications")
        assert url == "outsourcing/applications"

    def test_build_url_with_prefix(self, outsourcing_service: Client1cOutsourcingService) -> None:
        """Test _build_url preserves outsourcing/ prefix when present."""
        url = outsourcing_service._build_url("outsourcing/applications")
        assert url == "outsourcing/applications"
