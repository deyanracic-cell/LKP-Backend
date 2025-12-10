"""Unit tests for high-level Client1cBusinessService wrapper."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from core.srv.func.http_client import AbstractAsyncHTTP
from core.srv.messages_log import AbstractLogger
from core.srv.services.client1c_service import Client1cBusinessService


@pytest.fixture
def mock_api_client() -> AbstractAsyncHTTP:
    """Create mock API client.

    Returns:
        Mock API client instance
    """
    mock = MagicMock(spec=AbstractAsyncHTTP)
    mock.get = AsyncMock()
    mock.post = AsyncMock()
    mock.put = AsyncMock()
    mock.delete = AsyncMock()
    mock.patch = AsyncMock()
    return mock


@pytest.fixture
def mock_logger() -> AbstractLogger:
    """Create mock logger.

    Returns:
        Mock logger instance
    """
    mock = MagicMock(spec=AbstractLogger)
    mock.info = MagicMock()
    mock.error = MagicMock()
    return mock


@pytest.fixture
def client1c_service(mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger) -> Client1cBusinessService:
    """Create high-level Client1cBusinessService instance with mocked dependencies.

    Args:
        mock_api_client: Mock API client
        mock_logger: Mock logger

    Returns:
        Client1cBusinessService instance
    """
    return Client1cBusinessService(
        authorization="Basic test_auth",
        api_client=mock_api_client,
        logger_instance=mock_logger,
        base_url="https://test.example.com/api",
    )


class TestClient1cServiceHighLevelMethods:
    """Test high-level business methods."""

    @pytest.mark.asyncio
    async def test_get_cities(
        self, client1c_service: Client1cBusinessService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_cities method."""
        expected_result = {"error": 0, "messages": [], "data": [{"id": 1, "name": "Moscow"}]}

        mock_api_client.get.return_value = {"status_code": 200, "body": expected_result}

        result = await client1c_service.get_cities()

        assert result == expected_result
        mock_api_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_user_services(
        self, client1c_service: Client1cBusinessService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_user_services method."""
        expected_result = {"error": 0, "messages": [], "data": [{"service": "service1"}]}

        mock_api_client.get.return_value = {"status_code": 200, "body": expected_result}

        result = await client1c_service.get_user_services("test-uuid")

        assert result == expected_result
        mock_api_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_user_segments(
        self, client1c_service: Client1cBusinessService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_user_segments method."""
        expected_result = {"error": 0, "messages": [], "data": [{"segment": "segment1"}]}

        mock_api_client.get.return_value = {"status_code": 200, "body": expected_result}

        result = await client1c_service.get_user_segments("test-user-id")

        assert result == expected_result
        mock_api_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_user_suppliers(
        self, client1c_service: Client1cBusinessService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_user_suppliers method."""
        expected_result = {"error": 0, "messages": [], "data": [{"supplier": "supplier1"}]}

        mock_api_client.get.return_value = {"status_code": 200, "body": expected_result}

        result = await client1c_service.get_user_suppliers("test-uuid")

        assert result == expected_result
        mock_api_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_endpoint(
        self, client1c_service: Client1cBusinessService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test universal get_endpoint method."""
        expected_result = {"error": 0, "messages": [], "data": {}}

        mock_api_client.get.return_value = {"status_code": 200, "body": expected_result}

        result = await client1c_service.get_endpoint("custom/endpoint")

        assert result == expected_result
        mock_api_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_post_endpoint(
        self, client1c_service: Client1cBusinessService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test universal post_endpoint method."""
        expected_result = {"error": 0, "messages": ["Created"], "data": {"id": 1}}

        mock_api_client.post.return_value = {"status_code": 200, "body": expected_result}

        result = await client1c_service.post_endpoint("custom/endpoint", data={"test": "data"})

        assert result == expected_result
        mock_api_client.post.assert_called_once()
