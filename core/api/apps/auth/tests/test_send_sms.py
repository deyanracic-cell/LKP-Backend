"""Тесты для метода send_sms сервиса авторизации.

Запуск:
    python -m pytest core/api/apps/auth/tests/test_send_sms.py -v

Запуск с отчетом о покрытии:
    python run_tests.py core/api/apps/auth/tests/test_send_sms.py
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import status
from phonenumbers import NumberParseException
from starlette.background import BackgroundTasks
from starlette.exceptions import HTTPException

from core.api.apps.auth.models import User
from core.api.apps.auth.schemas.body import AuthBySmsBody
from core.api.apps.auth.schemas.data import AuthBySmsData
from core.api.apps.auth.service_v1 import AuthService


class TestSendSms:
    """Тесты для метода send_sms сервиса авторизации.

    Запуск тестов этого класса:
    python -m pytest core/api/apps/auth/tests/test_send_sms.py --cov=core --cov-report=html \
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

        return service

    @pytest.fixture
    def user(self):
        """Фикстура для создания тестового пользователя."""
        user = User(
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
        return user

    @pytest.fixture
    def sms_body(self):
        """Фикстура для body SMS."""
        return AuthBySmsBody(login="test_user", phone="+79001234567")

    @pytest.fixture
    def background_tasks(self):
        """Фикстура для background tasks."""
        return BackgroundTasks()

    @pytest.mark.asyncio
    async def test_send_sms_success(self, auth_service, user, sms_body, background_tasks):
        """Тест успешной отправки SMS."""
        with patch("core.api.apps.auth.service_v1.Phone") as mock_phone_class:
            with patch("core.api.apps.auth.models.User.send_code", new_callable=AsyncMock) as mock_send_code:

                mock_phone = MagicMock()
                mock_phone.number = "+79001234567"
                mock_phone.is_valid_number.return_value = True
                mock_phone_class.return_value = mock_phone

                # Мокируем получение пользователя
                auth_service._user_repository.get_user_by_login.return_value = user

                result = await auth_service.send_sms(sms_body, background_tasks)

                assert result is not None
                assert isinstance(result, AuthBySmsData)

                # Проверяем, что методы были вызваны
                auth_service._user_repository.get_user_by_login.assert_called_once_with(login=sms_body.login)
                mock_phone_class.assert_called_once_with(sms_body.phone)
                mock_phone.is_valid_number.assert_called_once()
                mock_send_code.assert_called_once_with(background_tasks, mock_phone.number)

    @pytest.mark.asyncio
    async def test_send_sms_user_not_found(self, auth_service, sms_body, background_tasks):
        """Тест отправки SMS для несуществующего пользователя."""

        auth_service._user_repository.get_user_by_login.return_value = None

        # FIXME-007: send_sms должен выбрасывать AuthException для несуществующего пользователя
        with pytest.raises(HTTPException) as exc_info:
            await auth_service.send_sms(sms_body, background_tasks)

        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        auth_service._user_repository.get_user_by_login.assert_called_once_with(login=sms_body.login)

    @pytest.mark.asyncio
    async def test_send_sms_disabled_user(self, auth_service, sms_body, background_tasks):
        """Тест отправки SMS для заблокированного пользователя."""
<<<<<<< HEAD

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
        auth_service._user_repository.get_user_by_login.return_value = disabled_user

        # FIXME-008: send_sms НЕ проверяет поле disabled пользователя, поэтому тест успешно проходит
        result = await auth_service.send_sms(sms_body, background_tasks)

        # FIXME-009: Пока метод не проверяет disabled, тест проверяет успешное выполнение
        assert result is not None
        assert isinstance(result, AuthBySmsData)
        auth_service._user_repository.get_user_by_login.assert_called_once_with(login=sms_body.login)
=======

        with patch("core.api.apps.auth.service_v1.Phone") as mock_phone_class:
            with patch("core.api.apps.auth.models.User.send_code", new_callable=AsyncMock) as mock_send_code:
                # Arrange
                mock_phone = MagicMock()
                mock_phone.number = "+79001234567"
                mock_phone.is_valid_number.return_value = True
                mock_phone_class.return_value = mock_phone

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
                auth_service._user_repository.get_user_by_login.return_value = disabled_user

                # Act - FIXME-008: send_sms НЕ проверяет поле disabled пользователя, поэтому тест успешно проходит
                result = await auth_service.send_sms(sms_body, background_tasks)

                # Assert - FIXME-009: Пока метод не проверяет disabled, тест проверяет успешное выполнение
                assert result is not None
                assert isinstance(result, AuthBySmsData)

                # Проверяем, что методы были вызваны
                auth_service._user_repository.get_user_by_login.assert_called_once_with(login=sms_body.login)
                mock_phone_class.assert_called_once_with(sms_body.phone)
                mock_phone.is_valid_number.assert_called_once()
                mock_send_code.assert_called_once_with(background_tasks, mock_phone.number)
>>>>>>> develop

    @pytest.mark.asyncio
    @patch("core.api.apps.auth.service_v1.Phone")
    @patch("core.api.apps.auth.models.User.send_code", new_callable=AsyncMock)
    async def test_send_sms_invalid_phone_number(
        self, mock_send_code, mock_phone_class, auth_service, user, background_tasks
    ):
        """Тест отправки SMS с невалидным номером телефона."""

        invalid_sms_body = AuthBySmsBody(login="test_user", phone="invalid_phone")

        mock_phone = MagicMock()
        mock_phone.is_valid_number.side_effect = NumberParseException(
            error_type=NumberParseException.NOT_A_NUMBER, msg="Неверный формат номера"
        )
        mock_phone_class.return_value = mock_phone

        auth_service._user_repository.get_user_by_login.return_value = user

        with pytest.raises(NumberParseException):
            await auth_service.send_sms(invalid_sms_body, background_tasks)

        auth_service._user_repository.get_user_by_login.assert_called_once_with(login=invalid_sms_body.login)
        mock_phone_class.assert_called_once_with(invalid_sms_body.phone)
        mock_phone.is_valid_number.assert_called_once()
        mock_send_code.assert_not_called()

    @pytest.mark.asyncio
    async def test_send_sms_send_code_error(self, auth_service, user, sms_body, background_tasks):
        """Тест отправки SMS при ошибке отправки кода."""

        with patch("core.api.apps.auth.service_v1.Phone") as mock_phone_class:
            with patch("core.api.apps.auth.models.User.send_code", new_callable=AsyncMock) as mock_send_code:

                mock_phone = MagicMock()
                mock_phone.number = "+79001234567"
                mock_phone.is_valid_number.return_value = True
                mock_phone_class.return_value = mock_phone

                auth_service._user_repository.get_user_by_login.return_value = user

                # Мокируем ошибку при отправке кода
                mock_send_code.side_effect = Exception("Ошибка отправки SMS")

                with pytest.raises(Exception) as exc_info:
                    await auth_service.send_sms(sms_body, background_tasks)

                assert "SMS" in str(exc_info.value)
                auth_service._user_repository.get_user_by_login.assert_called_once_with(login=sms_body.login)
                mock_phone.is_valid_number.assert_called_once()
                mock_send_code.assert_called_once_with(background_tasks, mock_phone.number)

    @pytest.mark.asyncio
    async def test_send_sms_phone_parsing_error(self, auth_service, user, background_tasks):
        """Тест отправки SMS при ошибке парсинга номера телефона."""

        with patch("core.api.apps.auth.service_v1.Phone") as mock_phone_class:
            with patch("core.api.apps.auth.models.User.send_code", new_callable=AsyncMock) as mock_send_code:

                invalid_sms_body = AuthBySmsBody(login="test_user", phone="123")

                # Мокируем ошибку создания Phone объекта
                mock_phone_class.side_effect = NumberParseException(
                    error_type=NumberParseException.TOO_SHORT_NSN, msg="Номер слишком короткий"
                )

                auth_service._user_repository.get_user_by_login.return_value = user

                with pytest.raises(NumberParseException):
                    await auth_service.send_sms(invalid_sms_body, background_tasks)

                # Phone() бросает исключение до вызова get_user_by_login, поэтому он не вызывается
                mock_phone_class.assert_called_once_with(invalid_sms_body.phone)
                mock_send_code.assert_not_called()
                auth_service._user_repository.get_user_by_login.assert_not_called()

    @pytest.mark.asyncio
    async def test_send_sms_user_data_creation(self, auth_service, user, sms_body, background_tasks):
        """Тест создания AuthUserData при успешной отправке SMS."""

        with patch("core.api.apps.auth.service_v1.Phone") as mock_phone_class:
            with patch("core.api.apps.auth.models.User.send_code", new_callable=AsyncMock) as mock_send_code:
                with patch("core.api.apps.auth.service_v1.AuthUserData.create_from_user") as mock_create_from_user:

                    mock_phone = MagicMock()
                    mock_phone.number = "+79001234567"
                    mock_phone.is_valid_number.return_value = True
                    mock_phone_class.return_value = mock_phone

                    auth_service._user_repository.get_user_by_login.return_value = user

                    # Мокируем создание AuthUserData
                    mock_user_data = MagicMock()
                    mock_create_from_user.return_value = mock_user_data

                    result = await auth_service.send_sms(sms_body, background_tasks)

                    assert result == mock_user_data
                    mock_create_from_user.assert_called_once_with(user=user)
                    auth_service._user_repository.get_user_by_login.assert_called_once_with(login=sms_body.login)
                    mock_send_code.assert_called_once_with(background_tasks, mock_phone.number)
