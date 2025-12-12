"""Unit tests for Client1cService."""

from unittest.mock import AsyncMock, MagicMock

import pytest
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse

from core.srv.func.http_client import AbstractAsyncHTTP
from core.srv.messages_log import AbstractLogger
from core.srv.services.client_1c.services.client_1c import Client1cService, MethodResult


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
def client_1c_service(mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger) -> Client1cService:
    """Create Client1cService instance with mocked dependencies.

    Args:
        mock_api_client: Mock API client
        mock_logger: Mock logger

    Returns:
        Client1cService instance
    """
    return Client1cService(
        authorization="Basic test_auth",
        api_client=mock_api_client,
        logger_instance=mock_logger,
        base_url="https://test.example.com/api",
    )


class TestClient1cServiceInit:
    """Test Client1cService initialization."""

    def test_init_with_base_url(self, mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger) -> None:
        """Test initialization with base URL."""
        service = Client1cService(
            authorization="Basic test",
            api_client=mock_api_client,
            logger_instance=mock_logger,
            base_url="https://example.com/",
        )

        # Check that trailing slash is removed
        assert service._Client1cService__base_url == "https://example.com"

    def test_init_without_base_url(self, mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger) -> None:
        """Test initialization without base URL."""
        service = Client1cService(authorization="Basic test", api_client=mock_api_client, logger_instance=mock_logger)

        assert service._Client1cService__base_url == ""


class TestClient1cServiceGetUrl:
    """Test _get_url method."""

    def test_get_url_with_relative_path(self, client_1c_service: Client1cService) -> None:
        """Test building URL with relative path."""
        url = client_1c_service._get_url("core/cities")
        assert url == "https://test.example.com/api/core/cities"

    def test_get_url_with_absolute_url(self, client_1c_service: Client1cService) -> None:
        """Test building URL with absolute URL."""
        url = client_1c_service._get_url("https://other.example.com/api/test")
        assert url == "https://other.example.com/api/test"

    def test_get_url_empty_raises_error(self, client_1c_service: Client1cService) -> None:
        """Test that empty URL raises ValueError."""
        with pytest.raises(ValueError, match="URL не может быть пустым"):
            client_1c_service._get_url("")


class TestClient1cServiceGet:
    """Test GET method."""

    @pytest.mark.asyncio
    async def test_get_success_json_response(
        self, client_1c_service: Client1cService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test successful GET request with JSONResponse result."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"error": 0, "messages": [], "data": [{"id": 1, "name": "Test"}]},
        }

        result = await client_1c_service.get("core/cities", method_result=MethodResult.JSONResponse)

        assert isinstance(result, JSONResponse)
        assert result.status_code == 200
        mock_api_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_success_data_result(
        self, client_1c_service: Client1cService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test successful GET request with Data result."""
        expected_data = {"error": 0, "messages": [], "data": [{"id": 1, "name": "Test"}]}

        mock_api_client.get.return_value = {"status_code": 200, "body": expected_data}

        result = await client_1c_service.get("core/cities", method_result=MethodResult.Data)

        assert result == expected_data
        mock_api_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_http_error_json_response(
        self, client_1c_service: Client1cService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test GET request with HTTP error (4xx/5xx) returns JSONResponse."""
        mock_api_client.get.return_value = {"status_code": 500, "body": {"error": "Server error"}}

        result = await client_1c_service.get("core/cities", method_result=MethodResult.JSONResponse)

        assert isinstance(result, JSONResponse)
        assert result.status_code == 400

    @pytest.mark.asyncio
    async def test_get_connection_error(
        self, client_1c_service: Client1cService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test GET request with connection error."""
        mock_api_client.get.return_value = {"status_code": None, "body": None, "error": Exception("Connection refused")}

        result = await client_1c_service.get("core/cities", method_result=MethodResult.JSONResponse)

        assert isinstance(result, JSONResponse)
        assert result.status_code == 400


class TestClient1cServicePost:
    """Test POST method."""

    @pytest.mark.asyncio
    async def test_post_success_with_dict(
        self, client_1c_service: Client1cService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test successful POST request with dict data."""
        expected_result = {"error": 0, "messages": ["Success"], "data": {"id": 1}}

        mock_api_client.post.return_value = {"status_code": 200, "body": expected_result}

        result = await client_1c_service.post("core/create", data={"name": "Test"})

        assert result == expected_result
        mock_api_client.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_post_success_with_string(
        self, client_1c_service: Client1cService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test successful POST request with string data."""
        expected_result = {"error": 0, "messages": [], "data": {}}

        mock_api_client.post.return_value = {"status_code": 200, "body": expected_result}

        result = await client_1c_service.post("core/create", data="raw string data")

        assert result == expected_result
        mock_api_client.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_post_1c_error(self, client_1c_service: Client1cService, mock_api_client: AbstractAsyncHTTP) -> None:
        """Test POST request with 1C application error."""
        mock_api_client.post.return_value = {
            "status_code": 200,
            "body": {"error": 1, "messages": ["Validation error"], "data": []},
        }

        with pytest.raises(HTTPException) as exc_info:
            await client_1c_service.post("core/create", data={"name": "Test"})

        assert exc_info.value.status_code == 400
        assert "Validation error" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_post_connection_error(
        self, client_1c_service: Client1cService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test POST request with connection error."""
        mock_api_client.post.side_effect = Exception("Connection refused")

        with pytest.raises(HTTPException) as exc_info:
            await client_1c_service.post("core/create", data={"name": "Test"})

        assert exc_info.value.status_code == 400
        assert "недоступен сервер 1с" in str(exc_info.value.detail)


class TestClient1cServicePut:
    """Test PUT method."""

    @pytest.mark.asyncio
    async def test_put_success(self, client_1c_service: Client1cService, mock_api_client: AbstractAsyncHTTP) -> None:
        """Test successful PUT request."""
        expected_result = {"error": 0, "messages": ["Updated"], "data": {"id": 1}}

        mock_api_client.put.return_value = {"status_code": 200, "body": expected_result}

        result = await client_1c_service.put("core/update/1", data={"name": "Updated"})

        assert result == expected_result
        mock_api_client.put.assert_called_once()


class TestClient1cServiceDelete:
    """Test DELETE method."""

    @pytest.mark.asyncio
    async def test_delete_success(self, client_1c_service: Client1cService, mock_api_client: AbstractAsyncHTTP) -> None:
        """Test successful DELETE request."""
        expected_result = {"error": 0, "messages": ["Deleted"], "data": {}}

        mock_api_client.delete.return_value = {"status_code": 200, "body": expected_result}

        result = await client_1c_service.delete("core/delete/1")

        assert result == expected_result
        mock_api_client.delete.assert_called_once()


class TestClient1cServicePatch:
    """Test PATCH method."""

    @pytest.mark.asyncio
    async def test_patch_success(self, client_1c_service: Client1cService, mock_api_client: AbstractAsyncHTTP) -> None:
        """Test successful PATCH request."""
        expected_result = {"error": 0, "messages": ["Patched"], "data": {"id": 1}}

        mock_api_client.patch.return_value = {"status_code": 200, "body": expected_result}

        result = await client_1c_service.patch("core/patch/1", data={"status": "active"})

        assert result == expected_result
        mock_api_client.patch.assert_called_once()
