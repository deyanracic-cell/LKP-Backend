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
            "body": {"exists_by_inn": True, "exists_by_email": False, "exists_by_phone": False},
        }
        mock_http_client.get.return_value = mock_response

        result = await corportal_service.check_supplier_exists(inn="1234567890")

        assert result == mock_response["body"]
        mock_http_client.get.assert_called_once_with(
            "https://cp-sand.samberi.com/api/lkp/checkSupplier.php", params={"inn": "1234567890"}
        )

    @pytest.mark.asyncio
    async def test_check_supplier_exists_endpoint_not_implemented(self, corportal_service, mock_http_client):
        """Тест проверки существования поставщика когда endpoint не реализован."""

        mock_response = {"error": True, "messages": ["Endpoint not found"]}
        mock_http_client.get.return_value = mock_response

        result = await corportal_service.check_supplier_exists(inn="1234567890")

        # должен возвращать стандартное значение status: false (текущая реализация)
        assert result == {"status": False}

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

        assert len(result) == 0
        assert result == []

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


class TestCorPortalServiceGetPassword:
    """Тесты для метода get_password CorPortalService.
    Запуск тестов этого класса:
    python -m pytest core/srv/services/tests/test_corportal_service.py::TestCorPortalServiceGetPassword \
    --cov=core/srv/services --cov-report=html --cov-report=term --cov-config=.coveragerc -v
    """

    @pytest.mark.asyncio
    async def test_get_password_success(self, corportal_service, mock_http_client):
        """Тест успешного получения пароля пользователя."""
        email = "test@example.com"
        company = 123
        expected_password = "secure_password_123"

        mock_response = {"body": '{"password": "' + expected_password + '"}'}
        mock_http_client.get.return_value = mock_response

        result = await corportal_service.get_password(email=email, company=company)

        assert result == expected_password
        mock_http_client.get.assert_called_once_with(
            "https://cp-sand.samberi.com/api/lkp/password.php", params={"email": email, "company": "123"}
        )

    @pytest.mark.asyncio
    async def test_get_password_api_error(self, corportal_service, mock_http_client):
        """Тест получения пароля когда API возвращает ошибку."""
        email = "test@example.com"
        company = 123

        mock_response = {"error": True, "messages": ["User not found"]}
        mock_http_client.get.return_value = mock_response

        result = await corportal_service.get_password(email=email, company=company)

        # Должен вернуть None при ошибке
        assert result is None

    @pytest.mark.asyncio
    async def test_get_password_unexpected_format(self, corportal_service, mock_http_client):
        """Тест получения пароля когда API возвращает неожиданный формат."""
        email = "test@example.com"
        company = 123

        # Ответ без поля data.password
        mock_response = {"body": "{}"}
        mock_http_client.get.return_value = mock_response

        result = await corportal_service.get_password(email=email, company=company)

        # Должен вернуть None при неожиданном формате
        assert result is None

    @pytest.mark.asyncio
    async def test_get_password_no_data_field(self, corportal_service, mock_http_client):
        """Тест получения пароля когда в ответе нет поля data."""
        email = "test@example.com"
        company = 123

        mock_response = {"something": "else"}
        mock_http_client.get.return_value = mock_response

        result = await corportal_service.get_password(email=email, company=company)

        # Должен вернуть None при отсутствии поля data
        assert result is None

    @pytest.mark.asyncio
    async def test_get_password_exception(self, corportal_service, mock_http_client):
        """Тест получения пароля когда HTTP запрос выбрасывает exception."""
        email = "test@example.com"
        company = 123

        mock_http_client.get.side_effect = Exception("Network error")

        result = await corportal_service.get_password(email=email, company=company)

        # Должен вернуть None при exception
        assert result is None

    @pytest.mark.asyncio
    async def test_get_password_empty_password(self, corportal_service, mock_http_client):
        """Тест получения пустого пароля."""
        email = "test@example.com"
        company = 123

        # The method expects {"body": "<json-string>"} format
        mock_response = {"body": '{"password": ""}'}
        mock_http_client.get.return_value = mock_response

        result = await corportal_service.get_password(email=email, company=company)

        # Should return empty string if API returns empty password
        assert result == ""

    @pytest.mark.asyncio
    async def test_get_password_none_response(self, corportal_service, mock_http_client):
        """Тест получения пароля когда API возвращает None."""
        email = "test@example.com"
        company = 123

        mock_http_client.get.return_value = None

        result = await corportal_service.get_password(email=email, company=company)

        # Должен вернуть None
        assert result is None


class TestCorPortalServiceDeleteUser:
    """Тесты для метода delete_user CorPortalService."""

    @pytest.mark.asyncio
    async def test_delete_user_success(self, corportal_service, mock_http_client):
        """Тест успешного удаления пользователя."""
        mock_response = {"status_code": 200, "body": {}}
        mock_http_client.post.return_value = mock_response

        result = await corportal_service.delete_user(
            inn="1234567890",
            name="Test Company LLC",
            fio="Ivanov Ivan Ivanovich",
            phone="+79991234567",
            email="test@example.com",
        )

        assert result is True
        mock_http_client.post.assert_called_once_with(
            "https://cp-sand.samberi.com/api/lkp/deleteUser.php",
            json={
                "inn": "1234567890",
                "name": "Test Company LLC",
                "user": {"fio": "Ivanov Ivan Ivanovich", "phone": "+79991234567", "email": "test@example.com"},
            },
        )

    @pytest.mark.asyncio
    async def test_delete_user_api_error_status(self, corportal_service, mock_http_client):
        """Тест удаления пользователя когда API возвращает не 200 статус."""
        mock_response = {"status_code": 500, "body": {"error": "Internal server error"}}
        mock_http_client.post.return_value = mock_response

        result = await corportal_service.delete_user(
            inn="1234567890", name="Test Company", fio="Ivanov I.I.", phone="+79001234567", email="user@test.com"
        )

        assert result is False

    @pytest.mark.asyncio
    async def test_delete_user_exception(self, corportal_service, mock_http_client):
        """Тест удаления пользователя при возникновении исключения."""
        mock_http_client.post.side_effect = Exception("Network error")

        result = await corportal_service.delete_user(
            inn="1234567890", name="Test Company", fio="Ivanov I.I.", phone="+79001234567", email="user@test.com"
        )

        # При exception должен вернуть False
        assert result is False

    @pytest.mark.asyncio
    async def test_delete_user_no_status_code_no_error(self, corportal_service, mock_http_client):
        """Тест удаления пользователя когда в ответе нет status_code, но нет и error."""
        mock_response = {"error": False, "body": {}}
        mock_http_client.post.return_value = mock_response

        result = await corportal_service.delete_user(
            inn="1234567890", name="Test Company", fio="Ivanov I.I.", phone="+79001234567", email="user@test.com"
        )

        # Должен вернуть True при отсутствии ошибки
        assert result is True

    @pytest.mark.asyncio
    async def test_delete_user_with_error_flag(self, corportal_service, mock_http_client):
        """Тест удаления пользователя когда API возвращает error: True."""
        mock_response = {"error": True, "body": {}}
        mock_http_client.post.return_value = mock_response

        result = await corportal_service.delete_user(
            inn="1234567890", name="Test Company", fio="Ivanov I.I.", phone="+79001234567", email="user@test.com"
        )

        # Должен вернуть False при error=True
        assert result is False
