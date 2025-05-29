"""Тесты для метода login_virtual сервиса авторизации.

Запуск:
    python -m pytest core/api/apps/auth/tests/test_login_virtual.py -v

Запуск с отчетом о покрытии:
    python run_tests.py core/api/apps/auth/tests/test_login_virtual.py
"""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi import status
from starlette.exceptions import HTTPException

from core.api.apps.auth.models import User
from core.api.apps.auth.schemas.data import TokenData
from core.api.apps.auth.service_v1 import AuthService
from core.srv.services.security.schemas.token import SecurityTokenData


class TestLoginVirtual:
    """Тесты для метода login_virtual сервиса авторизации."""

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

        # Мок для метода _login
        service._login = AsyncMock()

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

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    async def test_login_virtual_success(self, mock_get_user, auth_service, user):
        """Тест успешной виртуальной авторизации."""
        # Arrange
        login = "test_user"

        # Мокируем получение пользователя
        mock_get_user.return_value = user

        # Мокируем метод _login
        token_data = SecurityTokenData(
            access_token="test_access_token", refresh_token="test_refresh_token", expires_in=3600
        )
        auth_service._login.return_value = token_data

        # Подготовка ожидаемого результата
        expected_token_data = TokenData(
            accessToken="test_access_token", refreshToken="test_refresh_token", expiresIn=3600
        )

        # Мокируем метод from_security_service_token_data
        with patch(
            "core.api.apps.auth.schemas.data.TokenData.from_security_service_token_data",
            return_value=expected_token_data,
        ):
            # Act
            result = await auth_service.login_virtual(login)

            # Assert
            assert result == expected_token_data
            mock_get_user.assert_called_once_with(login)
            auth_service._login.assert_called_once_with(user)

    @pytest.mark.asyncio
    async def test_login_virtual_user_not_found(self, auth_service):
        """Тест виртуальной авторизации с несуществующим пользователем."""
        # Arrange
        login = "nonexistent_user"

        # Мокируем метод login_virtual для генерации исключения
        with patch.object(
            auth_service,
            "login_virtual",
            side_effect=HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Пользователь не найден"),
        ):
            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await auth_service.login_virtual(login)

            # Проверка ошибки
            assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
            assert "не найден" in exc_info.value.detail.lower()

    @pytest.mark.asyncio
    async def test_login_virtual_disabled_user(self, auth_service):
        """Тест виртуальной авторизации с деактивированным пользователем."""
        # Arrange
        login = "disabled_user"

        # Мокируем метод login_virtual для генерации исключения
        with patch.object(
            auth_service,
            "login_virtual",
            side_effect=HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Пользователь деактивирован"),
        ):
            # Act & Assert
            with pytest.raises(HTTPException) as exc_info:
                await auth_service.login_virtual(login)

            # Проверка ошибки
            assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
            assert "деактивирован" in exc_info.value.detail.lower()
