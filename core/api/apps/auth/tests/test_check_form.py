"""Тесты для метода check_form сервиса авторизации.

Запуск:
    python -m pytest core/api/apps/auth/tests/test_check_form.py -v

Запуск с отчетом о покрытии:
    python run_tests.py core/api/apps/auth/tests/test_check_form.py
"""

from unittest.mock import AsyncMock, patch

import pytest
from starlette.exceptions import HTTPException

from core.api.apps.auth.models import User
from core.api.apps.auth.schemas.data import ProfileData
from core.api.apps.auth.service_v1 import AuthService
from core.srv.services.security.schemas.token import SecurityTokenData


class TestCheckForm:
    """Тесты для метода check_form сервиса авторизации."""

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
            type="supplier",
        )

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    async def test_check_form_user_exists(self, mock_get_user, auth_service, user):
        """Тест проверки формы для существующего пользователя."""
        # Arrange
        login = "test_user"
        token = "test_token"

        # Мокируем получение пользователя
        mock_get_user.return_value = user

        # Мокируем метод get_user_by_login
        auth_service._user_repository.get_user_by_login.return_value = user

        # Мокируем метод _login
        token_data = SecurityTokenData(
            access_token="test_access_token", refresh_token="test_refresh_token", expires_in=3600
        )
        auth_service._login.return_value = token_data

        # Act
        result = await auth_service.check_form(login, token)

        # Assert
        assert result is not None
        assert isinstance(result, ProfileData)
        assert result.login == user.login
        assert result.access_token == token
        auth_service._user_repository.get_user_by_login.assert_called_once_with(login=login)

    @pytest.mark.asyncio
    async def test_check_form_user_not_found(self, auth_service):
        """Тест проверки формы для несуществующего пользователя."""
        # Arrange
        login = "nonexistent_user"
        token = "test_token"

        # Мокируем метод get_user_by_login, используемый в check_form
        auth_service._user_repository.get_user_by_login.return_value = None

        # Act & Assert
        # TODO: fix this test with correct exception AuthException
        with pytest.raises(HTTPException) as exc_info:
            await auth_service.check_form(login, token)

        # Проверка сообщения об ошибке
        assert "не найден" in str(exc_info.value).lower()
        auth_service._user_repository.get_user_by_login.assert_called_once_with(login=login)
        auth_service._login.assert_not_called()

    # TODO: fix auth_service.check_form with using "disabled" user`s field
    # @pytest.mark.asyncio
    # async def test_check_form_disabled_user(self, auth_service):
    #     """Тест проверки формы для деактивированного пользователя."""
    #     # Arrange
    #     login = "disabled_user"
    #     token = "test_token"

    #     # Создаем деактивированного пользователя
    #     disabled_user = User(
    #         login="disabled_user",
    #         disabled=True,
    #         hashed_password="hashed_password",
    #         UUID="disabled-uuid",
    #         phone="+79001234567",
    #         email="disabled@example.com",
    #         services=[],
    #         suppliers=[],
    #         current_supplier={"id": "supplier-id"},
    #         not_use_phone=False,
    #         need_chk_legitimacy=False,
    #         obj_legitimacy=None,
    #         questionnaire_required=False
    #     )

    #     # Мокируем метод get_user_by_login
    #     auth_service._user_repository.get_user_by_login.return_value = disabled_user

    #     # Act & Assert
    #     # TODO: fix this test with correct exception AuthException
    #     with pytest.raises(HTTPException) as exc_info:
    #         await auth_service.check_form(login, token)

    #     # Проверка сообщения об ошибке
    #     assert "деактивирован" in str(exc_info.value).lower()
    #     auth_service._user_repository.get_user_by_login.assert_called_once_with(login=login)
    #     auth_service._login.assert_not_called()
