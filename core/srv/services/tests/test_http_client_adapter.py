"""Тесты для HTTP Client Adapter implementation."""

from unittest.mock import patch

import pytest

from core.srv.services.http_client_adapter import HttpClientAdapter


@pytest.fixture
def http_client_adapter():
    """Создание экземпляра HTTP client adapter."""
    return HttpClientAdapter(headers={"Authorization": "Bearer test-token"})


class TestHttpClientAdapter:
    """Тесты для HttpClientAdapter."""

    @pytest.mark.asyncio
    async def test_get_request(self, http_client_adapter):
        """Тест GET запроса."""

        url = "https://api.example.com/data"
        params = {"page": 1, "limit": 10}
        headers = {"Accept": "application/json"}
        expected_response = {"data": [{"id": 1, "name": "test"}]}

        with patch.object(http_client_adapter._client, "get", return_value=expected_response) as mock_get:

            result = await http_client_adapter.get(url=url, headers=headers, params=params)

            assert result == expected_response
            mock_get.assert_called_once_with(url=url, headers=headers, params=params)

    @pytest.mark.asyncio
    async def test_post_request_with_json(self, http_client_adapter):
        """Тест POST запроса с JSON данными."""

        url = "https://api.example.com/create"
        json_data = {"name": "test", "value": 123}
        headers = {"Content-Type": "application/json"}
        expected_response = {"id": 1, "status": "created"}

        with patch.object(http_client_adapter._client, "post", return_value=expected_response) as mock_post:

            result = await http_client_adapter.post(url=url, headers=headers, json=json_data)

            assert result == expected_response
            mock_post.assert_called_once_with(url=url, headers=headers, params=None, data=None, json=json_data)

    @pytest.mark.asyncio
    async def test_post_request_with_data(self, http_client_adapter):
        """Тест POST запроса с строковыми данными."""

        url = "https://api.example.com/create"
        data = "raw string data"
        expected_response = {"status": "success"}

        with patch.object(http_client_adapter._client, "post", return_value=expected_response) as mock_post:

            result = await http_client_adapter.post(url=url, data=data)

            assert result == expected_response
            mock_post.assert_called_once_with(url=url, headers=None, params=None, data=data, json=None)

    @pytest.mark.asyncio
    async def test_put_request(self, http_client_adapter):
        """Тест PUT запроса."""

        url = "https://api.example.com/update/1"
        json_data = {"name": "updated"}
        expected_response = {"id": 1, "name": "updated", "status": "updated"}

        with patch.object(http_client_adapter._client, "put", return_value=expected_response) as mock_put:

            result = await http_client_adapter.put(url=url, json=json_data)

            assert result == expected_response
            mock_put.assert_called_once_with(url=url, headers=None, params=None, data=None, json=json_data)

    @pytest.mark.asyncio
    async def test_delete_request(self, http_client_adapter):
        """Тест DELETE запроса."""

        url = "https://api.example.com/delete/1"
        params = {"confirm": True}
        expected_response = {"status": "deleted"}

        with patch.object(http_client_adapter._client, "delete", return_value=expected_response) as mock_delete:

            result = await http_client_adapter.delete(url=url, params=params)

            assert result == expected_response
            mock_delete.assert_called_once_with(url=url, headers=None, params=params)

    @pytest.mark.asyncio
    async def test_patch_request(self, http_client_adapter):
        """Тест PATCH запроса."""

        url = "https://api.example.com/patch/1"
        json_data = {"status": "active"}
        expected_response = {"id": 1, "status": "active"}

        with patch.object(http_client_adapter._client, "patch", return_value=expected_response) as mock_patch:

            result = await http_client_adapter.patch(url=url, json=json_data)

            assert result == expected_response
            mock_patch.assert_called_once_with(url=url, headers=None, params=None, data=None, json=json_data)

    def test_client_initialization_with_headers(self):
        """Тест что клиент инициализируется с предоставленными заголовками."""

        custom_headers = {"Authorization": "Bearer custom-token", "X-Custom": "value"}

        adapter = HttpClientAdapter(headers=custom_headers)

        assert adapter._client.headers["Authorization"] == "Bearer custom-token"
        assert adapter._client.headers["X-Custom"] == "value"

    def test_client_initialization_without_headers(self):
        """Тест что клиент инициализируется с пустыми заголовками когда заголовки не предоставлены."""

        adapter = HttpClientAdapter()

        # должен иметь стандартные заголовки от AsyncBaseApi
        assert "Accept" in adapter._client.headers
        assert "Content-Type" in adapter._client.headers
        assert "User-Agent" in adapter._client.headers
