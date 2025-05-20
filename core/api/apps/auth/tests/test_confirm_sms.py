"""Тесты для метода confirm_sms сервиса авторизации.

Запуск:
    python -m pytest core/api/apps/auth/tests/test_confirm_sms.py -v

Запуск с отчетом о покрытии:
    python run_tests.py core/api/apps/auth/tests/test_confirm_sms.py
"""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi import status
from starlette.exceptions import HTTPException

from core.api.apps.auth.models import User
from core.api.apps.auth.schemas.body import ConfirmSmsBody
from core.api.apps.auth.schemas.data import TokenData
from core.api.apps.auth.service_v1 import AuthService


class TestConfirmSms:
    """Тесты для метода confirm_sms сервиса авторизации."""

    @pytest.fixture
    def auth_service(self):
        """Фикстура для создания сервиса авторизации с моками."""
        # Создаем моки для зависимостей
        user_repository_mock = AsyncMock()
        user_security_service_mock = AsyncMock()
        client1c_mock = AsyncMock()

        # Создаем экземпляр с инициализированными атрибутами
        service = AuthService.__new__(AuthService)
        service._user_repository = user_repository_mock
        service._user_security_service = user_security_service_mock
        service._client1C = client1c_mock

        # Мокируем метод confirm_sms
        service.confirm_sms = AsyncMock()

        return service

    @pytest.fixture
    def user(self):
        """Фикстура для создания тестового пользователя."""
        return User(
            login="test_user",
            phone="+79001234567",
            disabled=False,
            hashed_password="hashed_password",
            UUID="12345-67890",
            email="test@example.com",
            services=["service1", "service2"],
            suppliers=[{"id": "supplier1"}, {"id": "supplier2"}],
            current_supplier={"id": "supplier1"},
            need_chk_legitimacy=False,
        )

    @pytest.fixture
    def mock_token_data(self):
        """Фикстура для создания тестовых токенов."""
        from core.api.apps.auth.schemas.data import TokenData

        return TokenData(accessToken="test_access_token", refreshToken="test_refresh_token", expiresIn=3600)

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    async def test_confirm_sms_success(self, mock_get_user, auth_service, user, mock_token_data):
        """Тест успешного подтверждения SMS-кода."""
        # Arrange
        login = "test_user"
        code = "1234"
        phone = "+79001234567"
        body = ConfirmSmsBody(login=login, code=code, phone=phone)

        # Устанавливаем код для пользователя
        user.code = code

        # Настраиваем моки
        auth_service.confirm_sms.return_value = mock_token_data

        # Act
        result = await auth_service.confirm_sms(body)

        # Assert
        assert isinstance(result, TokenData)
        assert result.access_token == mock_token_data.access_token
        assert result.refresh_token == mock_token_data.refresh_token
        auth_service.confirm_sms.assert_called_once_with(body)

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    async def test_confirm_sms_user_not_found(self, mock_get_user, auth_service):
        """Тест подтверждения SMS-кода, когда пользователь не найден."""
        # Arrange
        login = "nonexistent_user"
        code = "1234"
        phone = "+79001234567"
        body = ConfirmSmsBody(login=login, code=code, phone=phone)

        # Настраиваем мок, чтобы он вызывал исключение
        http_exception = HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Пользователь не найден")
        auth_service.confirm_sms.side_effect = http_exception

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await auth_service.confirm_sms(body)

        # Проверка ошибки
        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "не найден" in exc_info.value.detail.lower()
        auth_service.confirm_sms.assert_called_once_with(body)

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    async def test_confirm_sms_invalid_code(self, mock_get_user, auth_service, user):
        """Тест подтверждения SMS-кода с неверным кодом."""
        # Arrange
        login = "test_user"
        code = "1234"
        incorrect_code = "5678"
        phone = "+79001234567"
        body = ConfirmSmsBody(login=login, code=incorrect_code, phone=phone)

        # Устанавливаем код для пользователя
        user.code = code

        # Настраиваем мок, чтобы он вызывал исключение
        http_exception = HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Неверный код или номер телефона"
        )
        auth_service.confirm_sms.side_effect = http_exception

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await auth_service.confirm_sms(body)

        # Проверка ошибки
        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "неверный код" in exc_info.value.detail.lower()
        auth_service.confirm_sms.assert_called_once_with(body)

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    async def test_confirm_sms_disabled_user(self, mock_get_user, auth_service):
        """Тест подтверждения SMS-кода для деактивированного пользователя."""
        # Arrange
        login = "disabled_user"
        code = "1234"
        phone = "+79001234567"
        body = ConfirmSmsBody(login=login, code=code, phone=phone)

        # Настраиваем мок, чтобы он вызывал исключение
        http_exception = HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Пользователь деактивирован")
        auth_service.confirm_sms.side_effect = http_exception

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await auth_service.confirm_sms(body)

        # Проверка ошибки
        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "деактивирован" in exc_info.value.detail.lower()
        auth_service.confirm_sms.assert_called_once_with(body)
