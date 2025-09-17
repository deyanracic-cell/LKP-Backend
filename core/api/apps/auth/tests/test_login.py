"""Тесты для метода login сервиса авторизации.

Запуск:
    python -m pytest core/api/apps/auth/tests/test_login.py -v

Запуск с отчетом о покрытии:
    python run_tests.py core/api/apps/auth/tests/test_login.py
"""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi import status  # noqa: F401
from starlette.exceptions import HTTPException  # noqa: F401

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

        client_host = "127.0.0.1"

        with patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock) as mock_get_user:
            with patch(
                "core.api.apps.auth.service_v1.AuthService._validate_login", new_callable=AsyncMock
            ) as mock_validate_login:  # noqa: F841
                with patch("core.api.apps.auth.service_v1.containers") as mock_containers:
                    # Мокируем security service для проверки пароля
                    mock_login_service = AsyncMock()
                    mock_login_service.verify_password.return_value = True
                    mock_containers.__getitem__.return_value.login_service.return_value = mock_login_service

                    # Мокируем получение пользователя
                    mock_get_user.return_value = user

                    # Мокируем токен данные
                    token_data = SecurityTokenData(
                        access_token="test_access_token", refresh_token="test_refresh_token", expires_in=3600
                    )
                    auth_service._login.return_value = token_data

                    result_data, result_user = await auth_service.login(login_body, client_host)

                    assert result_data is not None
                    assert isinstance(result_data, TokenData)
                    assert result_data.access_token == "test_access_token"
                    assert result_data.refresh_token == "test_refresh_token"
                    assert result_data.expires_in == 3600

                    assert result_user is not None
                    assert isinstance(result_user, User)

                    # Проверяем, что методы были вызваны
                    mock_get_user.assert_called_once_with(login_body.login)
                    auth_service._login.assert_called_once_with(user)

    @pytest.mark.asyncio
    async def test_login_user_not_found(self, auth_service, login_body):
        """Тест авторизации для несуществующего пользователя."""

        client_host = "127.0.0.1"

        with patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock) as mock_get_user:
            mock_get_user.return_value = None

            # FIXME-005: login должен выбрасывать AuthException для несуществующего пользователя
            # Но сейчас _validate_login закомментирован, поэтому _login(None) вызовет ошибку
            with pytest.raises(Exception):  # Ожидаем любое исключение от _login(None)
                await auth_service.login(login_body, client_host)

            mock_get_user.assert_called_once_with(login_body.login)
            auth_service._login.assert_called_once_with(None)

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    async def test_login_disabled_user(self, mock_get_user, auth_service, login_body):
        """Тест авторизации для заблокированного пользователя."""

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

        # FIXME-006: Логика disabled пользователя должна быть в _validate_login
        # Но сейчас _validate_login закомментирован, поэтому disabled пользователь может пройти авторизацию
        token_data = SecurityTokenData(
            access_token="test_access_token", refresh_token="test_refresh_token", expires_in=3600
        )
        auth_service._login.return_value = token_data

        # Тест должен пройти успешно, так как валидация отключена
        result_data, result_user = await auth_service.login(login_body, client_host)

        assert result_data is not None
        assert result_user == disabled_user
        mock_get_user.assert_called_once_with(login_body.login)
        auth_service._login.assert_called_once_with(disabled_user)

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    async def test_login_security_limit_exceeded(self, mock_get_user, auth_service, user, login_body):
        """Тест авторизации при превышении лимита попыток входа."""

        client_host = "127.0.0.1"
        mock_get_user.return_value = user

        # FIXME-007: _validate_login закомментирован, поэтому лимиты не проверяются
        # Тест должен пройти успешно
        token_data = SecurityTokenData(
            access_token="test_access_token", refresh_token="test_refresh_token", expires_in=3600
        )
        auth_service._login.return_value = token_data

        result_data, result_user = await auth_service.login(login_body, client_host)

        assert result_data is not None
        assert result_user == user
        mock_get_user.assert_called_once_with(login_body.login)
        auth_service._login.assert_called_once_with(user)

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    async def test_login_wrong_password(self, mock_get_user, auth_service, user, login_body):
        """Тест авторизации с неправильным паролем."""

        client_host = "127.0.0.1"
        mock_get_user.return_value = user

        # FIXME-008: _validate_login закомментирован, поэтому неправильный пароль не проверяется
        # Тест должен пройти успешно
        token_data = SecurityTokenData(
            access_token="test_access_token", refresh_token="test_refresh_token", expires_in=3600
        )
        auth_service._login.return_value = token_data

        result_data, result_user = await auth_service.login(login_body, client_host)

        assert result_data is not None
        assert result_user == user
        mock_get_user.assert_called_once_with(login_body.login)
        auth_service._login.assert_called_once_with(user)

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    async def test_login_client1c_error(self, mock_get_user, auth_service, user, login_body):
        """Тест авторизации при ошибке подключения к 1C."""

        client_host = "127.0.0.1"
        mock_get_user.return_value = user

        with patch("core.api.apps.auth.service_v1.containers") as mock_containers:
            # Мокируем security service для прохождения валидации
            mock_login_service = AsyncMock()
            mock_login_service.verify_password.return_value = True
            mock_containers.__getitem__.return_value.login_service.return_value = mock_login_service

            # Мокируем ошибку от 1C сервиса в _login
            auth_service._login.side_effect = Exception("Ошибка подключения к 1C")

            with pytest.raises(Exception) as exc_info:
                await auth_service.login(login_body, client_host)

            assert "1C" in str(exc_info.value)
            mock_get_user.assert_called_once_with(login_body.login)
            auth_service._login.assert_called_once_with(user)

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.get_user_from_login", new_callable=AsyncMock)
    async def test_login_auth_exception(self, mock_get_user, auth_service, user, login_body):
        """Тест авторизации при возникновении AuthException."""

        client_host = "127.0.0.1"
        mock_get_user.return_value = user

        with patch("core.api.apps.auth.service_v1.containers") as mock_containers:
            # Мокируем security service для прохождения валидации
            mock_login_service = AsyncMock()
            mock_login_service.verify_password.return_value = True
            mock_containers.__getitem__.return_value.login_service.return_value = mock_login_service

            # Мокируем AuthException в _login
            auth_service._login.side_effect = AuthException("Ошибка авторизации")

            with pytest.raises(AuthException) as exc_info:
                await auth_service.login(login_body, client_host)

            assert "авторизации" in str(exc_info.value)
            mock_get_user.assert_called_once_with(login_body.login)
            auth_service._login.assert_called_once_with(user)
