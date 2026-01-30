"""Unit tests for Client1cInvoicesService."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from core.srv.func.http_client import AbstractAsyncHTTP
from core.srv.messages_log import AbstractLogger
from core.srv.services.client1c_lkp_api.invoices import Client1cInvoicesService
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
def invoices_service(
    mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger
) -> Client1cInvoicesService:
    """Create Client1cInvoicesService instance."""
    return Client1cInvoicesService(
        authorization="Basic test_auth",
        api_client=mock_api_client,
        logger_instance=mock_logger,
        base_url="https://test.example.com/api",
    )


class TestClient1cInvoicesService:
    """Test Client1cInvoicesService methods."""

    @pytest.mark.asyncio
    async def test_get_filters_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_filters returns filters data."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": {"stores": ["store1"], "segments": ["seg1"]}},
        }

        result = await invoices_service.get_filters("sup123", "2024-01-01", "2024-01-31", True, {"page": 1})

        mock_api_client.get.assert_called_once()
        assert result == {"data": {"stores": ["store1"], "segments": ["seg1"]}}

    @pytest.mark.asyncio
    async def test_get_invoices_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_invoices returns invoices list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "inv1", "number": "INV-001"}]},
        }

        result = await invoices_service.get_invoices("sup123", "2024-01-01", "2024-01-31", False)

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "inv1", "number": "INV-001"}]}

    @pytest.mark.asyncio
    async def test_get_invoices_excel_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_invoices_excel returns excel report."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": {"file_url": "https://example.com/report.xlsx"}},
        }

        result = await invoices_service.get_invoices_excel("sup123", "2024-01-01", "2024-01-31", True, None)

        mock_api_client.get.assert_called_once()
        assert result == {"data": {"file_url": "https://example.com/report.xlsx"}}

    @pytest.mark.asyncio
    async def test_get_invoice_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_invoice returns single invoice data."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": {"id": "inv1", "number": "INV-001", "amount": 1000}},
        }

        result = await invoices_service.get_invoice("inv1")

        mock_api_client.get.assert_called_once()
        assert result == {"data": {"id": "inv1", "number": "INV-001", "amount": 1000}}

    @pytest.mark.asyncio
    async def test_get_invoice_excel_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_invoice_excel returns excel for single invoice."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": {"file_url": "https://example.com/invoice.xlsx"}},
        }

        result = await invoices_service.get_invoice_excel("inv1")

        mock_api_client.get.assert_called_once()
        assert result == {"data": {"file_url": "https://example.com/invoice.xlsx"}}

    @pytest.mark.asyncio
    async def test_get_registers_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_registers returns registers list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "reg1", "number": "REG-001"}]},
        }

        result = await invoices_service.get_registers("sup123", "2024-01-01", "2024-01-31")

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "reg1", "number": "REG-001"}]}

    @pytest.mark.asyncio
    async def test_get_register_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_register returns single register data."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": {"id": "reg1", "number": "REG-001", "invoices_count": 5}},
        }

        result = await invoices_service.get_register("reg1")

        mock_api_client.get.assert_called_once()
        assert result == {"data": {"id": "reg1", "number": "REG-001", "invoices_count": 5}}

    @pytest.mark.asyncio
    async def test_get_statistic_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_statistic returns statistics data."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": {"total_invoices": 100, "total_amount": 50000}},
        }

        result = await invoices_service.get_statistic("sup123")

        mock_api_client.get.assert_called_once()
        assert result == {"data": {"total_invoices": 100, "total_amount": 50000}}

    @pytest.mark.asyncio
    async def test_add_register_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test add_register creates new register."""
        mock_api_client.post.return_value = {
            "status_code": 200,
            "body": {"data": {"id": "reg_new", "number": "REG-NEW"}},
        }

        data = {"number": "REG-NEW", "invoices": ["inv1", "inv2"]}
        result = await invoices_service.add_register(data)

        mock_api_client.post.assert_called_once()
        assert result == {"data": {"id": "reg_new", "number": "REG-NEW"}}

    @pytest.mark.asyncio
    async def test_save_register_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test save_register updates existing register."""
        mock_api_client.put.return_value = {
            "status_code": 200,
            "body": {"data": {"id": "reg1", "number": "REG-UPDATED"}},
        }

        data = {"number": "REG-UPDATED", "invoices": ["inv1", "inv2", "inv3"]}
        result = await invoices_service.save_register("reg1", data)

        mock_api_client.put.assert_called_once()
        assert result == {"data": {"id": "reg1", "number": "REG-UPDATED"}}

    @pytest.mark.asyncio
    async def test_delete_register_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test delete_register removes register."""
        mock_api_client.delete.return_value = {
            "status_code": 200,
            "body": {"data": {"success": True}},
        }

        result = await invoices_service.delete_register("reg1")

        mock_api_client.delete.assert_called_once()
        assert result == {"data": {"success": True}}

    @pytest.mark.asyncio
    async def test_send_register_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test send_register sends register for processing."""
        mock_api_client.put.return_value = {
            "status_code": 200,
            "body": {"data": {"status": "sent"}},
        }

        result = await invoices_service.send_register("reg1")

        mock_api_client.put.assert_called_once()
        assert result == {"data": {"status": "sent"}}

    @pytest.mark.asyncio
    async def test_check_documents_success(
        self, invoices_service: Client1cInvoicesService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test check_documents validates invoices for register."""
        mock_api_client.post.return_value = {
            "status_code": 200,
            "body": {"data": {"valid": True, "errors": []}},
        }

        data = {"invoices": ["inv1", "inv2"]}
        result = await invoices_service.check_documents("reg1", data)

        mock_api_client.post.assert_called_once()
        assert result == {"data": {"valid": True, "errors": []}}

    def test_build_url_without_prefix(self, invoices_service: Client1cInvoicesService) -> None:
        """Test _build_url adds invoices/ prefix when missing."""
        url = invoices_service._build_url("documents/invoices")
        assert url == "invoices/documents/invoices"

    def test_build_url_with_prefix(self, invoices_service: Client1cInvoicesService) -> None:
        """Test _build_url preserves invoices/ prefix when present."""
        url = invoices_service._build_url("invoices/documents/invoices")
        assert url == "invoices/documents/invoices"
