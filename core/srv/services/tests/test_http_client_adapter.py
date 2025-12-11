"""Тесты для HTTP Client Adapter implementation."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from core.srv.func.http_client import AbstractAsyncHTTP
from core.srv.services.http_client_adapter import HttpClientAdapter


@pytest.fixture
def mock_http_client() -> AbstractAsyncHTTP:
    """Создание мока HTTP клиента."""
    mock = MagicMock(spec=AbstractAsyncHTTP)
    mock.get = AsyncMock()
    mock.post = AsyncMock()
    mock.put = AsyncMock()
    mock.delete = AsyncMock()
    mock.patch = AsyncMock()
    mock.headers = {"Authorization": "Bearer test-token"}
    return mock


@pytest.fixture
def http_client_adapter(mock_http_client: AbstractAsyncHTTP) -> HttpClientAdapter:
    """Создание экземпляра HTTP client adapter с моком."""
    return HttpClientAdapter(http_client=mock_http_client)


class TestHttpClientAdapter:
    """Тесты для HttpClientAdapter."""

    @pytest.mark.asyncio
    async def test_get_request(self, http_client_adapter, mock_http_client):
        """Тест GET запроса."""
        url = "https://api.example.com/data"
        params = {"page": 1, "limit": 10}
        headers = {"Accept": "application/json"}
        expected_response = {"data": [{"id": 1, "name": "test"}]}

        mock_http_client.get.return_value = expected_response

        result = await http_client_adapter.get(url=url, headers=headers, params=params)

        assert result == expected_response
        mock_http_client.get.assert_called_once_with(url=url, headers=headers, params=params)

    @pytest.mark.asyncio
    async def test_post_request_with_json(self, http_client_adapter, mock_http_client):
        """Тест POST запроса с JSON данными."""
        url = "https://api.example.com/create"
        json_data = {"name": "test", "value": 123}
        headers = {"Content-Type": "application/json"}
        expected_response = {"id": 1, "status": "created"}

        mock_http_client.post.return_value = expected_response

        result = await http_client_adapter.post(url=url, headers=headers, json=json_data)

        assert result == expected_response
        mock_http_client.post.assert_called_once_with(url=url, headers=headers, params=None, data=None, json=json_data)

    @pytest.mark.asyncio
    async def test_post_request_with_data(self, http_client_adapter, mock_http_client):
        """Тест POST запроса с строковыми данными."""
        url = "https://api.example.com/create"
        data = "raw string data"
        expected_response = {"status": "success"}

        mock_http_client.post.return_value = expected_response

        result = await http_client_adapter.post(url=url, data=data)

        assert result == expected_response
        mock_http_client.post.assert_called_once_with(url=url, headers=None, params=None, data=data, json=None)

    @pytest.mark.asyncio
    async def test_put_request(self, http_client_adapter, mock_http_client):
        """Тест PUT запроса."""
        url = "https://api.example.com/update/1"
        json_data = {"name": "updated"}
        expected_response = {"id": 1, "name": "updated", "status": "updated"}

        mock_http_client.put.return_value = expected_response

        result = await http_client_adapter.put(url=url, json=json_data)

        assert result == expected_response
        mock_http_client.put.assert_called_once_with(url=url, headers=None, params=None, data=None, json=json_data)

    @pytest.mark.asyncio
    async def test_delete_request(self, http_client_adapter, mock_http_client):
        """Тест DELETE запроса."""
        url = "https://api.example.com/delete/1"
        params = {"confirm": True}
        expected_response = {"status": "deleted"}

        mock_http_client.delete.return_value = expected_response

        result = await http_client_adapter.delete(url=url, params=params)

        assert result == expected_response
        mock_http_client.delete.assert_called_once_with(url=url, headers=None, params=params)

    @pytest.mark.asyncio
    async def test_patch_request(self, http_client_adapter, mock_http_client):
        """Тест PATCH запроса."""
        url = "https://api.example.com/patch/1"
        json_data = {"status": "active"}
        expected_response = {"id": 1, "status": "active"}

        mock_http_client.patch.return_value = expected_response

        result = await http_client_adapter.patch(url=url, json=json_data)

        assert result == expected_response
        mock_http_client.patch.assert_called_once_with(url=url, headers=None, params=None, data=None, json=json_data)

    def test_client_initialization(self, mock_http_client: AbstractAsyncHTTP):
        """Тест что адаптер правильно инициализируется с HTTP клиентом."""
        adapter = HttpClientAdapter(http_client=mock_http_client)

        assert adapter._client == mock_http_client
        assert hasattr(adapter._client, "get")
        assert hasattr(adapter._client, "post")
