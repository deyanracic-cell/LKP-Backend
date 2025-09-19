"""Тесты для метода login сервиса авторизации.

Запуск:
    python -m pytest core/api/apps/auth/tests/test_login.py -v

Запуск с отчетом о покрытии:
    python run_tests.py core/api/apps/auth/tests/test_login.py
"""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi import status
from starlette.exceptions import HTTPException

from core.api.apps.auth.exceptions import AuthException
from core.api.apps.auth.models import User
from core.api.apps.auth.schemas.body import AuthLoginBody
from core.api.apps.auth.schemas.data import TokenData
from core.api.apps.auth.service_v1 import AuthService
from core.srv.services.security.schemas.token import SecurityTokenData


class TestLogin:
    """Тесты для метода login сервиса авторизации.

    Запуск тестов этого класса:
    python -m pytest core/api/apps/auth/tests/test_login.py --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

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

        # Мокируем внутренние методы
        service._login = AsyncMock()
        service.user_get_services = AsyncMock(return_value=["service1", "service2"])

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

    @pytest.fixture
    def login_body(self):
        """Фикстура для body логина."""
        return AuthLoginBody(login="test_user", password="test_password")

    @pytest.mark.asyncio
    async def test_login_success(self, auth_service, user, login_body):
        """Тест успешной авторизации."""
        # Arrange
        client_host = "127.0.0.1"

        with patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock) as mock_get_user:
            with patch(
                "core.api.apps.auth.service_v1.AuthService._validate_login", new_callable=AsyncMock
            ) as mock_validate_login:
                # Мокируем получение пользователя
                mock_get_user.return_value = user

                # Мокируем валидацию логина (пропускаем проверку пароля)
                mock_validate_login.return_value = None

                # Мокируем токен данные
                token_data = SecurityTokenData(
                    access_token="test_access_token", refresh_token="test_refresh_token", expires_in=3600
                )
                auth_service._login.return_value = token_data

                # Act
                result_data, result_user = await auth_service.login(login_body, client_host)

                # Assert
                assert result_data is not None
                assert isinstance(result_data, TokenData)
                assert result_data.access_token == "test_access_token"
                assert result_data.refresh_token == "test_refresh_token"
                assert result_data.expires_in == 3600

                assert result_user is not None
                assert isinstance(result_user, User)

                # Проверяем, что методы были вызваны
                mock_get_user.assert_called_once_with(login_body.login)
                mock_validate_login.assert_called_once_with(login_body.login, login_body.password, user, client_host)
                auth_service._login.assert_called_once_with(user)

    @pytest.mark.asyncio
    async def test_login_user_not_found(self, auth_service, login_body):
        """Тест авторизации для несуществующего пользователя."""
        # Arrange
        client_host = "127.0.0.1"

        with patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock) as mock_get_user:
            mock_get_user.return_value = None

            # Act & Assert
            # FIXME-005: login должен выбрасывать AuthException для несуществующего пользователя
            with pytest.raises(HTTPException) as exc_info:
                await auth_service.login(login_body, client_host)

            # Проверка сообщения об ошибке
            assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
            mock_get_user.assert_called_once_with(login_body.login)
            auth_service._login.assert_not_called()

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    @patch("core.api.apps.auth.service_v1.AuthService._validate_login", new_callable=AsyncMock)
    async def test_login_disabled_user(self, mock_validate_login, mock_get_user, auth_service, login_body):
        """Тест авторизации для заблокированного пользователя."""
        # Arrange
        client_host = "127.0.0.1"
        disabled_user = User(
            login="test_user",
            disabled=True,
            hashed_password="hashed_password",
            UUID="disabled-uuid",
            phone="+79001234567",
            email="disabled@example.com",
            services=[],
            suppliers=[],
            current_supplier={"id": "supplier-id"},
            need_chk_legitimacy=False,
        )
        mock_get_user.return_value = disabled_user

        # Мокируем _validate_login чтобы выбросить исключение для заблокированного пользователя
        mock_validate_login.side_effect = HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Пользователь заблокирован"
        )

        # Act & Assert
        # FIXME-006: login должен выбрасывать AuthException для заблокированного пользователя
        with pytest.raises(HTTPException) as exc_info:
            await auth_service.login(login_body, client_host)

        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "заблокирован" in str(exc_info.value.detail).lower()
        mock_get_user.assert_called_once_with(login_body.login)
        mock_validate_login.assert_called_once_with(login_body.login, login_body.password, disabled_user, client_host)
        auth_service._login.assert_not_called()

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    @patch("core.api.apps.auth.service_v1.AuthService._validate_login", new_callable=AsyncMock)
    async def test_login_security_limit_exceeded(
        self, mock_validate_login, mock_get_user, auth_service, user, login_body
    ):
        """Тест авторизации при превышении лимита попыток входа."""
        # Arrange
        client_host = "127.0.0.1"
        mock_get_user.return_value = user

        # Мокируем исключение превышения лимита в _validate_login
        mock_validate_login.side_effect = HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Превышен лимит попыток входа"
        )

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await auth_service.login(login_body, client_host)

        assert exc_info.value.status_code == status.HTTP_429_TOO_MANY_REQUESTS
        mock_get_user.assert_called_once_with(login_body.login)
        mock_validate_login.assert_called_once_with(login_body.login, login_body.password, user, client_host)
        auth_service._login.assert_not_called()

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    @patch("core.api.apps.auth.service_v1.AuthService._validate_login", new_callable=AsyncMock)
    async def test_login_wrong_password(self, mock_validate_login, mock_get_user, auth_service, user, login_body):
        """Тест авторизации с неправильным паролем."""
        # Arrange
        client_host = "127.0.0.1"
        mock_get_user.return_value = user

        # Мокируем неправильный пароль в _validate_login
        mock_validate_login.side_effect = HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Неверный логин или пароль"
        )

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await auth_service.login(login_body, client_host)

        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "пароль" in str(exc_info.value.detail).lower()
        mock_get_user.assert_called_once_with(login_body.login)
        mock_validate_login.assert_called_once_with(login_body.login, login_body.password, user, client_host)
        auth_service._login.assert_not_called()

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    @patch("core.api.apps.auth.service_v1.AuthService._validate_login", new_callable=AsyncMock)
    async def test_login_client1c_error(self, mock_validate_login, mock_get_user, auth_service, user, login_body):
        """Тест авторизации при ошибке подключения к 1C."""
        # Arrange
        client_host = "127.0.0.1"
        mock_get_user.return_value = user

        # Пропускаем валидацию
        mock_validate_login.return_value = None

        # Мокируем ошибку от 1C сервиса в _login
        auth_service._login.side_effect = Exception("Ошибка подключения к 1C")

        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            await auth_service.login(login_body, client_host)

        assert "1C" in str(exc_info.value)
        mock_get_user.assert_called_once_with(login_body.login)
        mock_validate_login.assert_called_once_with(login_body.login, login_body.password, user, client_host)
        auth_service._login.assert_called_once_with(user)

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    @patch("core.api.apps.auth.service_v1.AuthService._validate_login", new_callable=AsyncMock)
    async def test_login_auth_exception(self, mock_validate_login, mock_get_user, auth_service, user, login_body):
        """Тест авторизации при возникновении AuthException."""
        # Arrange
        client_host = "127.0.0.1"
        mock_get_user.return_value = user

        # Пропускаем валидацию
        mock_validate_login.return_value = None

        # Мокируем AuthException в _login
        auth_service._login.side_effect = AuthException("Ошибка авторизации")

        # Act & Assert
        with pytest.raises(AuthException) as exc_info:
            await auth_service.login(login_body, client_host)

        assert "авторизации" in str(exc_info.value)
        mock_get_user.assert_called_once_with(login_body.login)
        mock_validate_login.assert_called_once_with(login_body.login, login_body.password, user, client_host)
        auth_service._login.assert_called_once_with(user)
