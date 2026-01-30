"""Unit tests for SmsService."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from core.srv.services.protocols import HttpClientProtocol
from core.srv.services.sms_service import SmsService


@pytest.fixture
def mock_http_client() -> HttpClientProtocol:
    """Create mock HTTP client."""
    mock = MagicMock(spec=HttpClientProtocol)
    mock.post = AsyncMock()
    return mock


@pytest.fixture
def sms_service(mock_http_client: HttpClientProtocol) -> SmsService:
    """Create SmsService instance."""
    return SmsService(
        http_client=mock_http_client,
        base_url="https://sms.example.com",
        login="test_login",
        password="test_password",
    )


class TestSmsService:
    """Test SmsService methods."""

    @pytest.mark.asyncio
    async def test_send_sms_success(self, sms_service: SmsService, mock_http_client: HttpClientProtocol) -> None:
        """Test send_sms returns True on successful send."""
        mock_http_client.post.return_value = {"status_code": 200, "body": {"success": True}}

        result = await sms_service.send_sms("+79991234567", "Test message")

        mock_http_client.post.assert_called_once()
        assert result is True

    @pytest.mark.asyncio
    async def test_send_sms_failure_status(
        self, sms_service: SmsService, mock_http_client: HttpClientProtocol
    ) -> None:
        """Test send_sms returns False on non-200 status."""
        mock_http_client.post.return_value = {"status_code": 400, "body": {"error": "Bad request"}}

        result = await sms_service.send_sms("+79991234567", "Test message")

        mock_http_client.post.assert_called_once()
        assert result is False

    @pytest.mark.asyncio
    async def test_send_sms_exception(self, sms_service: SmsService, mock_http_client: HttpClientProtocol) -> None:
        """Test send_sms returns False on exception."""
        mock_http_client.post.side_effect = Exception("Network error")

        result = await sms_service.send_sms("+79991234567", "Test message")

        mock_http_client.post.assert_called_once()
        assert result is False

    @pytest.mark.asyncio
    async def test_get_sms_status_returns_unknown(self, sms_service: SmsService) -> None:
        """Test get_sms_status returns unknown status (stub method)."""
        result = await sms_service.get_sms_status("+79991234567", "123456")

        assert result["phone"] == "+79991234567"
        assert result["code"] == "123456"
        assert result["status"] == "unknown"
        assert "message" in result

    def test_parse_sms_response_success(self, sms_service: SmsService) -> None:
        """Test parse_sms_response successfully parses JSON."""
        text = '{"status": "delivered", "message_id": "12345"}'
        result = SmsService.parse_sms_response(text)

        assert result["success"] is True
        assert result["data"]["status"] == "delivered"
        assert result["data"]["message_id"] == "12345"

    def test_parse_sms_response_invalid_json(self, sms_service: SmsService) -> None:
        """Test parse_sms_response handles invalid JSON."""
        text = "invalid json"
        result = SmsService.parse_sms_response(text)

        assert result["success"] is False
        assert "error" in result
