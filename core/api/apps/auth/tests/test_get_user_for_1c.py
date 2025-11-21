"""Тесты для метода get_user_for_1c сервиса авторизации.

Запуск:
    python -m pytest core/api/apps/auth/tests/test_get_user_for_1c.py -v

Запуск с отчетом о покрытии:
    python run_tests.py core/api/apps/auth/tests/test_get_user_for_1c.py
"""

from unittest.mock import AsyncMock

import pytest
from starlette.exceptions import HTTPException

from core.api.apps.auth.models import User
from core.api.apps.auth.service_v1 import AuthService


class TestGetUserFor1C:
    """Тесты для метода get_user_for_1c сервиса авторизации."""

    @pytest.fixture
    def auth_service(self):
        """Фикстура для создания сервиса авторизации с моками."""
        # Создаем моки для зависимостей
        user_repository_mock = AsyncMock()
        user_security_service_mock = AsyncMock()
        client1c_mock = AsyncMock()
        sms_service_mock = AsyncMock()
        corportal_service_mock = AsyncMock()

        # Создаем экземпляр с инициализированными атрибутами
        service = AuthService.__new__(AuthService)
        service._user_repository = user_repository_mock
        service._user_security_service = user_security_service_mock
        service._client1c_service = client1c_mock
        service._sms_service = sms_service_mock
        service._corportal_service = corportal_service_mock

        return service

    @pytest.fixture
    def user(self):
        """Фикстура для создания тестового пользователя."""
        return User(
            login="test_user",
            phone="+79001234567",
            disabled=False,
            hashed_password="$2b$12$hashedpassword",
            UUID="12345-67890",
            email="test@example.com",
            name="Иванов Иван Иванович",
            services=["service1", "service2"],
            suppliers=[{"id": "supplier1"}, {"id": "supplier2"}],
            current_supplier={"id": "supplier1"},
            need_chk_legitimacy=False,
            type="supplier",
        )

    @pytest.mark.asyncio
    async def test_get_user_for_1c_user_exists(self, auth_service, user):
        """Тест получения пользователя для 1C - пользователь существует."""
        login = "test_user"

        # Мокируем получение пользователя из репозитория
        auth_service._user_repository.get_user_by_login.return_value = user

        result = await auth_service.get_user_for_1c(login)

        # Проверяем результат
        assert result is not None
        assert isinstance(result, User)
        assert result.login == user.login
        assert result.hashed_password == user.hashed_password
        assert result.name == user.name

        # Проверяем, что метод репозитория был вызван
        auth_service._user_repository.get_user_by_login.assert_called_once_with(login=login)

    @pytest.mark.asyncio
    async def test_get_user_for_1c_user_not_found(self, auth_service):
        """Тест получения пользователя для 1C - пользователь не найден."""
        login = "nonexistent_user"

        # Мокируем метод get_user_by_login - возвращаем None
        auth_service._user_repository.get_user_by_login.return_value = None

        # Ожидаем HTTPException с кодом 400
        with pytest.raises(HTTPException) as exc_info:
            await auth_service.get_user_for_1c(login)

        # Проверка сообщения об ошибке
        assert exc_info.value.status_code == 400
        assert "не найден" in str(exc_info.value.detail).lower()
        auth_service._user_repository.get_user_by_login.assert_called_once_with(login=login)

    @pytest.mark.asyncio
    async def test_get_user_for_1c_with_empty_name(self, auth_service, user):
        """Тест получения пользователя для 1C - пользователь без имени."""
        login = "test_user"
        user.name = None

        # Мокируем получение пользователя из репозитория
        auth_service._user_repository.get_user_by_login.return_value = user

        result = await auth_service.get_user_for_1c(login)

        # Проверяем результат
        assert result is not None
        assert isinstance(result, User)
        assert result.login == user.login
        assert result.name is None

        # Проверяем, что метод репозитория был вызван
        auth_service._user_repository.get_user_by_login.assert_called_once_with(login=login)
