"""Тесты для CorPortal сервиса использующего подход наследования."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from core.api.apps.registration.exceptions import RegistrationException
from core.srv.services.corportal_service import CorPortalService


@pytest.fixture
def mock_http_client():
    """Мок HTTP клиента для тестирования."""
    client = MagicMock()
    client.get = AsyncMock()
    client.post = AsyncMock()
    return client


@pytest.fixture
def corportal_service(mock_http_client):
    """Создание CorPortal сервиса с мок HTTP клиентом."""
    return CorPortalService(http_client=mock_http_client, base_url="https://cp-sand.samberi.com")


class TestCorPortalService:
    """Тесты для CorPortalService."""

    @pytest.mark.asyncio
    async def test_register_partner_success(self, corportal_service, mock_http_client):
        """Тест успешного регистрации партнера."""

        registration_data = {"inn": "1234567890", "name": "Test Company"}
        mock_response = {"error": False, "id": "12345", "status": "success"}
        mock_http_client.post.return_value = mock_response

        result = await corportal_service.register_partner(registration_data)

        assert result == mock_response
        mock_http_client.post.assert_called_once_with(
            "https://cp-sand.samberi.com/api/lkp/registrationSupplier.php", json=registration_data
        )

    @pytest.mark.asyncio
    async def test_register_partner_api_error(self, corportal_service, mock_http_client):
        """Тест регистрации партнера с ошибкой API."""

        registration_data = {"inn": "1234567890", "name": "Test Company"}
        mock_response = {"error": True, "messages": ["Invalid INN"]}
        mock_http_client.post.return_value = mock_response

        with pytest.raises(RegistrationException) as exc_info:
            await corportal_service.register_partner(registration_data)

        assert "Invalid INN" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_check_supplier_exists_success(self, corportal_service, mock_http_client):
        """Тест успешного проверки существования поставщика."""

        mock_response = {
            "error": False,
            "data": {"exists_by_inn": True, "exists_by_email": False, "exists_by_phone": False},
        }
        mock_http_client.get.return_value = mock_response

        result = await corportal_service.check_supplier_exists(inn="1234567890")

        assert result == mock_response["data"]
        mock_http_client.get.assert_called_once_with(
            "https://cp-sand.samberi.com/api/lkp/checkSupplier.php", params={"inn": "1234567890"}
        )

    @pytest.mark.asyncio
    async def test_check_supplier_exists_endpoint_not_implemented(self, corportal_service, mock_http_client):
        """Тест проверки существования поставщика когда endpoint не реализован."""

        mock_response = {"error": True, "messages": ["Endpoint not found"]}
        mock_http_client.get.return_value = mock_response

        result = await corportal_service.check_supplier_exists(inn="1234567890")

        # должен возвращать стандартные значения false
        assert result == {"exists_by_inn": False, "exists_by_email": False, "exists_by_phone": False}

    @pytest.mark.asyncio
    async def test_get_wares_groups_success(self, corportal_service, mock_http_client):
        """Тест успешного получения групп товаров."""

        mock_response = {
            "error": False,
            "body": [
                {
                    "group_id": "1",
                    "group_name": "Electronics",
                    "group_code": 1,
                    "segments": ["ELECTRONICS"],
                    "payment_deferment": 30,
                },
                {"group_id": "2", "group_name": "Automotive", "group_code": 2, "segments": ["AUTO"]},
            ],
        }
        mock_http_client.get.return_value = mock_response

        result = await corportal_service.get_wares_groups()

        assert result == mock_response["body"]
        mock_http_client.get.assert_called_once_with("https://cp-sand.samberi.com/api/lkp/waresGroups.php")

    @pytest.mark.asyncio
    async def test_get_wares_groups_endpoint_not_implemented(self, corportal_service, mock_http_client):
        """Тест получения групп товаров когда endpoint не реализован."""

        mock_response = {"error": True, "messages": ["Endpoint not found"]}
        mock_http_client.get.return_value = mock_response

        result = await corportal_service.get_wares_groups()

        # должен возвращать стандартные группы товаров
        assert len(result) == 5
        assert result[0]["group_id"] == "1"
        assert result[0]["group_name"] == "Автомобильные товары"
        assert result[0]["group_code"] == 1
        assert result[0]["segments"] == ["AUTO"]

    def test_decode_utf8_escapes_with_escaped_text(self, corportal_service):
        """Тест декодирования UTF-8 escape с экранированным текстом."""

        escaped_text = "\\x41\\x42\\x43"  # ABC в hex

        result = corportal_service._decode_utf8_escapes(escaped_text)

        assert result == "ABC"

    def test_decode_utf8_escapes_with_normal_text(self, corportal_service):
        """Тест декодирования UTF-8 escape с обычным текстом."""

        normal_text = "Normal text"

        result = corportal_service._decode_utf8_escapes(normal_text)

        assert result == "Normal text"

    def test_decode_utf8_escapes_with_invalid_encoding(self, corportal_service):
        """Тест декодирования UTF-8 escape с невалидным кодированием."""

        invalid_text = "\\xGG\\xHH"  # невалидные hex последовательности

        result = corportal_service._decode_utf8_escapes(invalid_text)

        # должен возвращать исходный текст если декодирование не удалось
        assert result == "\\xGG\\xHH"
