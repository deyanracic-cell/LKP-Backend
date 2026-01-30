"""Unit tests for client1c_lkp_api core API clients."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from core.srv.func.http_client import AbstractAsyncHTTP
from core.srv.messages_log import AbstractLogger
from core.srv.services.client1c_lkp_api.core import (
    CitiesApiClient,
    SegmentsApiClient,
    StoresApiClient,
    SupplierApiClient,
    UserApiClient,
    WaresGroupsApiClient,
)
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


class TestCitiesApiClient:
    """Test CitiesApiClient."""

    @pytest.fixture
    def cities_client(self, mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger) -> CitiesApiClient:
        """Create CitiesApiClient instance."""
        return CitiesApiClient(
            authorization="Basic test_auth",
            api_client=mock_api_client,
            logger_instance=mock_logger,
            base_url="https://test.example.com/api",
        )

    @pytest.mark.asyncio
    async def test_get_all_cities_success(
        self, cities_client: CitiesApiClient, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_all returns cities list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "1", "name": "Moscow"}, {"id": "2", "name": "SPB"}]},
        }

        result = await cities_client.get_all()

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "1", "name": "Moscow"}, {"id": "2", "name": "SPB"}]}


class TestUserApiClient:
    """Test UserApiClient."""

    @pytest.fixture
    def user_client(self, mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger) -> UserApiClient:
        """Create UserApiClient instance."""
        return UserApiClient(
            authorization="Basic test_auth",
            api_client=mock_api_client,
            logger_instance=mock_logger,
            base_url="https://test.example.com/api",
        )

    @pytest.mark.asyncio
    async def test_get_segments_success(self, user_client: UserApiClient, mock_api_client: AbstractAsyncHTTP) -> None:
        """Test get_segments returns user segments."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "seg1", "name": "Segment 1"}]},
        }

        result = await user_client.get_segments("user123")

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "seg1", "name": "Segment 1"}]}

    @pytest.mark.asyncio
    async def test_get_services_success(self, user_client: UserApiClient, mock_api_client: AbstractAsyncHTTP) -> None:
        """Test get_services returns user services."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "svc1", "name": "Service 1"}]},
        }

        result = await user_client.get_services("user-uuid-123")

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "svc1", "name": "Service 1"}]}

    @pytest.mark.asyncio
    async def test_get_suppliers_success(
        self, user_client: UserApiClient, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_suppliers returns user suppliers."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "sup1", "name": "Supplier 1"}]},
        }

        result = await user_client.get_suppliers("user-uuid-123")

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "sup1", "name": "Supplier 1"}]}


class TestSupplierApiClient:
    """Test SupplierApiClient."""

    @pytest.fixture
    def supplier_client(
        self, mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger
    ) -> SupplierApiClient:
        """Create SupplierApiClient instance."""
        return SupplierApiClient(
            authorization="Basic test_auth",
            api_client=mock_api_client,
            logger_instance=mock_logger,
            base_url="https://test.example.com/api",
        )

    @pytest.mark.asyncio
    async def test_get_available_stores_success(
        self, supplier_client: SupplierApiClient, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_available_stores returns stores list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "store1", "name": "Store 1"}]},
        }

        result = await supplier_client.get_available_stores("sup123", {"filter": "active"})

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "store1", "name": "Store 1"}]}

    @pytest.mark.asyncio
    async def test_get_available_segments_success(
        self, supplier_client: SupplierApiClient, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_available_segments returns segments list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "seg1", "name": "Segment 1"}]},
        }

        result = await supplier_client.get_available_segments("sup123")

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "seg1", "name": "Segment 1"}]}

    @pytest.mark.asyncio
    async def test_get_available_producers_success(
        self, supplier_client: SupplierApiClient, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_available_producers returns producers list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "prod1", "name": "Producer 1"}]},
        }

        result = await supplier_client.get_available_producers("sup123", None)

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "prod1", "name": "Producer 1"}]}

    @pytest.mark.asyncio
    async def test_get_wares_groups_success(
        self, supplier_client: SupplierApiClient, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_wares_groups returns wares groups list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "wg1", "name": "Wares Group 1"}]},
        }

        result = await supplier_client.get_wares_groups("sup123")

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "wg1", "name": "Wares Group 1"}]}


class TestSegmentsApiClient:
    """Test SegmentsApiClient."""

    @pytest.fixture
    def segments_client(
        self, mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger
    ) -> SegmentsApiClient:
        """Create SegmentsApiClient instance."""
        return SegmentsApiClient(
            authorization="Basic test_auth",
            api_client=mock_api_client,
            logger_instance=mock_logger,
            base_url="https://test.example.com/api",
        )

    @pytest.mark.asyncio
    async def test_get_all_segments_success(
        self, segments_client: SegmentsApiClient, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_all returns segments list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "seg1", "name": "Segment 1"}]},
        }

        result = await segments_client.get_all()

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "seg1", "name": "Segment 1"}]}


class TestStoresApiClient:
    """Test StoresApiClient."""

    @pytest.fixture
    def stores_client(self, mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger) -> StoresApiClient:
        """Create StoresApiClient instance."""
        return StoresApiClient(
            authorization="Basic test_auth",
            api_client=mock_api_client,
            logger_instance=mock_logger,
            base_url="https://test.example.com/api",
        )

    @pytest.mark.asyncio
    async def test_get_all_stores_success(
        self, stores_client: StoresApiClient, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_all returns stores list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "store1", "name": "Store 1"}]},
        }

        result = await stores_client.get_all()

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "store1", "name": "Store 1"}]}


class TestWaresGroupsApiClient:
    """Test WaresGroupsApiClient."""

    @pytest.fixture
    def wares_groups_client(
        self, mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger
    ) -> WaresGroupsApiClient:
        """Create WaresGroupsApiClient instance."""
        return WaresGroupsApiClient(
            authorization="Basic test_auth",
            api_client=mock_api_client,
            logger_instance=mock_logger,
            base_url="https://test.example.com/api",
        )

    @pytest.mark.asyncio
    async def test_get_all_wares_groups_success(
        self, wares_groups_client: WaresGroupsApiClient, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_all returns wares groups list."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": [{"id": "wg1", "name": "Wares Group 1"}]},
        }

        result = await wares_groups_client.get_all()

        mock_api_client.get.assert_called_once()
        assert result == {"data": [{"id": "wg1", "name": "Wares Group 1"}]}
