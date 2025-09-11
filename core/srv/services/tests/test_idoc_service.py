"""Тесты для реализации сервиса Idoc."""

from unittest.mock import AsyncMock, patch

import pytest

from core.srv.services.idoc_service import IdocService


@pytest.fixture
def mock_http_client():
    """Создать мок HTTP-клиента."""
    return AsyncMock()


@pytest.fixture
def idoc_service(mock_http_client):
    """Создать экземпляр сервиса Idoc с мок HTTP-клиентом."""
    return IdocService(http_client=mock_http_client)


class TestIdocService:
    """Тестовые случаи для IdocService."""

    @pytest.mark.asyncio
    async def test_check_supplier_status_success_true(self, idoc_service, mock_http_client):
        """Тест успешной проверки статуса поставщика, возвращающей True."""

        inn = "1234567890"
        mock_http_client.get.return_value = {"status_code": 200, "body": "is_supplier=true"}

        result = await idoc_service.check_supplier_status(inn)

        assert result is True
        mock_http_client.get.assert_called_once()
        call_args = mock_http_client.get.call_args
        assert inn in str(call_args)

    @pytest.mark.asyncio
    async def test_check_supplier_status_success_false(self, idoc_service, mock_http_client):
        """Тест успешной проверки статуса поставщика, возвращающей False."""

        inn = "1234567890"
        mock_http_client.get.return_value = {"status_code": 200, "body": "is_supplier=false"}

        result = await idoc_service.check_supplier_status(inn)

        assert result is False
        mock_http_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_check_supplier_status_exception(self, idoc_service, mock_http_client):
        """Тест обработки исключения при проверке статуса поставщика."""

        inn = "1234567890"
        mock_http_client.get.side_effect = Exception("Network error")

        result = await idoc_service.check_supplier_status(inn)

        assert result is None
        mock_http_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_check_supplier_status_logs_error_on_exception(self, idoc_service, mock_http_client):
        """Тест логирования ошибки при исключении."""

        inn = "1234567890"
        mock_http_client.get.side_effect = Exception("Network error")

        with patch("core.srv.services.idoc_service.logger") as mock_logger:
            result = await idoc_service.check_supplier_status(inn)

            assert result is None
            mock_logger.error.assert_called_once()
            error_call = mock_logger.error.call_args[0][0]
            assert inn in error_call
            assert "Network error" in error_call

    @pytest.mark.asyncio
    async def test_get_transport_cities_success(self, idoc_service, mock_http_client):
        """Тест успешного получения городов доставки."""

        cities_data = [{"id": 1, "name": "Москва"}, {"id": 2, "name": "СПб"}]
        mock_http_client.get.return_value = {"status_code": 200, "body": cities_data}

        result = await idoc_service.get_transport_cities()

        assert result == cities_data
        mock_http_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_transport_cities_error(self, idoc_service, mock_http_client):
        """Тест обработки ошибки при получении городов доставки."""

        mock_http_client.get.return_value = {"status_code": 500, "body": "Internal server error"}

        result = await idoc_service.get_transport_cities()

        assert result is None
        mock_http_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_transport_cities_exception(self, idoc_service, mock_http_client):
        """Тест обработки исключения при получении городов доставки."""

        mock_http_client.get.side_effect = Exception("Connection timeout")

        result = await idoc_service.get_transport_cities()

        assert result is None
        mock_http_client.get.assert_called_once()
