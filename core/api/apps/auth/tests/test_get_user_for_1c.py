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
    async def test_get_user_for_1c_user_exists_with_password(self, auth_service, user):
        """Тест получения пользователя для 1C с паролем из внешнего сервиса."""
        email = "test@example.com"
        company = 123
        external_password = "external_password_from_portal"

        # Мокируем получение пользователя из репозитория
        auth_service._user_repository.get_user_by_login.return_value = user

        # Мокируем получение пароля из внешнего сервиса
        auth_service._corportal_service.get_password.return_value = external_password

        db_user, password = await auth_service.get_user_for_1c(email, company)

        # Проверяем результат
        assert db_user is not None
        assert isinstance(db_user, User)
        assert db_user.login == user.login
        assert db_user.name == user.name
        assert password == external_password

        # Проверяем, что методы были вызваны с правильными параметрами
        auth_service._user_repository.get_user_by_login.assert_called_once_with(login=email)
        auth_service._corportal_service.get_password.assert_called_once_with(email=email, company=company)

    @pytest.mark.asyncio
    async def test_get_user_for_1c_user_not_found(self, auth_service):
        """Тест получения пользователя для 1C - пользователь не найден."""
        email = "nonexistent@example.com"
        company = 123

        # Мокируем метод get_user_by_login - возвращаем None
        auth_service._user_repository.get_user_by_login.return_value = None

        # Ожидаем HTTPException с кодом 400
        with pytest.raises(HTTPException) as exc_info:
            await auth_service.get_user_for_1c(email, company)

        # Проверка сообщения об ошибке
        assert exc_info.value.status_code == 400
        assert "не найден" in str(exc_info.value.detail).lower()
        auth_service._user_repository.get_user_by_login.assert_called_once_with(login=email)
        # Пароль не должен запрашиваться если пользователь не найден
        auth_service._corportal_service.get_password.assert_not_called()

    @pytest.mark.asyncio
    async def test_get_user_for_1c_password_none(self, auth_service, user):
        """Тест получения пользователя для 1C - внешний сервис вернул None для пароля."""
        email = "test@example.com"
        company = 123

        # Мокируем получение пользователя из репозитория
        auth_service._user_repository.get_user_by_login.return_value = user

        # Мокируем получение пароля - внешний сервис вернул None
        auth_service._corportal_service.get_password.return_value = None

        db_user, password = await auth_service.get_user_for_1c(email, company)

        # Проверяем результат - пользователь найден, но пароль None
        assert db_user is not None
        assert isinstance(db_user, User)
        assert db_user.login == user.login
        assert password is None

        # Проверяем, что методы были вызваны
        auth_service._user_repository.get_user_by_login.assert_called_once_with(login=email)
        auth_service._corportal_service.get_password.assert_called_once_with(email=email, company=company)
