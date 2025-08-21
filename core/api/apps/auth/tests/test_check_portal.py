"""Тесты для метода check_portal сервиса авторизации.

Запуск:
    python -m pytest core/api/apps/auth/tests/test_check_portal.py -v

Запуск с отчетом о покрытии:
    python -m pytest core/api/apps/auth/tests/test_check_portal.py --cov=core --cov-report=term --cov-report=html \
    --cov-config=.coveragerc -v
"""

from unittest.mock import AsyncMock, patch

import pytest

from core.api.apps.auth.exceptions import (
    CheckFormException,
    CheckSupplierException,
    FormSupplierException,
    RegistrationSupplierException,
    WaresGroupsException,
)
from core.api.apps.auth.service_v1 import AuthService


class TestCheckPortal:
    """Тесты для check_portal функциональности.

    Запуск тестов этого класса:
    python -m pytest core/api/apps/auth/tests/test_check_portal.py::TestCheckPortal --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml -v
    """

    @pytest.mark.asyncio
    async def test_check_portal_all_endpoints_ok(self, auth_service: AuthService):
        """Тест check_portal когда все эндпоинты работают нормально."""
        # Arrange
        success_response = {"status_code": 200, "body": {"data": "ok"}}

        with patch("core.api.apps.auth.service_v1.AsyncBaseApi") as mock_http_class:
            mock_http_client = AsyncMock()
            mock_http_class.return_value = mock_http_client
            # Все 5 эндпоинтов отвечают успешно
            mock_http_client.get = AsyncMock(return_value=success_response)

            # Act
            # Не должно быть исключений
            await auth_service.check_portal()

            # Assert
            # Проверяем что были вызваны все 5 эндпоинтов
            assert mock_http_client.get.call_count == 5

            calls = mock_http_client.get.call_args_list
            expected_endpoints = [
                "api/lkp/waresGroups.php",
                "api/lkp/registrationSupplier.php",
                "api/lkp/formSupplier.php",
                "api/lkp/checkSupplier.php",
                "api/lkp/checkForm.php",
            ]

            for i, endpoint in enumerate(expected_endpoints):
                assert endpoint in calls[i][0][0]

    @pytest.mark.asyncio
    async def test_check_portal_wares_groups_fails_first(self, auth_service: AuthService):
        """Тест fail-fast: первый эндпоинт waresGroups.php падает."""
        # Arrange
        error_response = {"status_code": 401, "body": {"error": "Unauthorized"}}

        with patch("core.api.apps.auth.service_v1.AsyncBaseApi") as mock_http_class:
            mock_http_client = AsyncMock()
            mock_http_class.return_value = mock_http_client
            mock_http_client.get = AsyncMock(return_value=error_response)

            # Act & Assert
            with pytest.raises(WaresGroupsException) as excinfo:
                await auth_service.check_portal()

            # Проверяем сообщение об ошибке
            error_message = str(excinfo.value)
            assert "Портал Битрикс недоступен" in error_message
            assert "api/lkp/waresGroups.php" in error_message

            # Проверяем fail-fast: только первый эндпоинт был вызван
            assert mock_http_client.get.call_count == 1
            calls = mock_http_client.get.call_args_list
            assert "api/lkp/waresGroups.php" in calls[0][0][0]

    @pytest.mark.asyncio
    async def test_check_portal_registration_supplier_fails_second(self, auth_service: AuthService):
        """Тест fail-fast: второй эндпоинт registrationSupplier.php падает."""
        # Arrange
        success_response = {"status_code": 200, "body": {"data": "ok"}}
        error_response = {"status_code": 404, "body": {"error": "Not found"}}

        with patch("core.api.apps.auth.service_v1.AsyncBaseApi") as mock_http_class:
            mock_http_client = AsyncMock()
            mock_http_class.return_value = mock_http_client
            # Первый успешен, второй падает
            mock_http_client.get = AsyncMock(side_effect=[success_response, error_response])

            # Act & Assert
            with pytest.raises(RegistrationSupplierException) as excinfo:
                await auth_service.check_portal()

            # Проверяем сообщение об ошибке
            error_message = str(excinfo.value)
            assert "Портал Битрикс недоступен" in error_message
            assert "api/lkp/registrationSupplier.php" in error_message

            # Проверяем fail-fast: только два эндпоинта были вызваны
            assert mock_http_client.get.call_count == 2

    @pytest.mark.asyncio
    async def test_check_portal_form_supplier_fails_third(self, auth_service: AuthService):
        """Тест fail-fast: третий эндпоинт formSupplier.php падает."""
        # Arrange
        success_response = {"status_code": 200, "body": {"data": "ok"}}
        error_response = {"status_code": 500, "body": {"error": "Internal error"}}

        with patch("core.api.apps.auth.service_v1.AsyncBaseApi") as mock_http_class:
            mock_http_client = AsyncMock()
            mock_http_class.return_value = mock_http_client
            # Первые два успешны, третий падает
            mock_http_client.get = AsyncMock(side_effect=[success_response, success_response, error_response])

            # Act & Assert
            with pytest.raises(FormSupplierException) as excinfo:
                await auth_service.check_portal()

            # Проверяем сообщение об ошибке
            error_message = str(excinfo.value)
            assert "Портал Битрикс недоступен" in error_message
            assert "api/lkp/formSupplier.php" in error_message

            # Проверяем fail-fast: только три эндпоинта были вызваны
            assert mock_http_client.get.call_count == 3

    @pytest.mark.asyncio
    async def test_check_portal_check_supplier_fails_fourth(self, auth_service: AuthService):
        """Тест fail-fast: четвертый эндпоинт checkSupplier.php падает."""
        # Arrange
        success_response = {"status_code": 200, "body": {"data": "ok"}}
        error_response = {"status_code": 403, "body": {"error": "Forbidden"}}

        with patch("core.api.apps.auth.service_v1.AsyncBaseApi") as mock_http_class:
            mock_http_client = AsyncMock()
            mock_http_class.return_value = mock_http_client
            # Первые три успешны, четвертый падает
            mock_http_client.get = AsyncMock(
                side_effect=[success_response, success_response, success_response, error_response]
            )

            # Act & Assert
            with pytest.raises(CheckSupplierException) as excinfo:
                await auth_service.check_portal()

            # Проверяем сообщение об ошибке
            error_message = str(excinfo.value)
            assert "Портал Битрикс недоступен" in error_message
            assert "api/lkp/checkSupplier.php" in error_message

            # Проверяем fail-fast: только четыре эндпоинта были вызваны
            assert mock_http_client.get.call_count == 4

    @pytest.mark.asyncio
    async def test_check_portal_check_form_fails_fifth(self, auth_service: AuthService):
        """Тест fail-fast: пятый эндпоинт checkForm.php падает."""
        # Arrange
        success_response = {"status_code": 200, "body": {"data": "ok"}}
        error_response = {"status_code": 502, "body": {"error": "Bad gateway"}}

        with patch("core.api.apps.auth.service_v1.AsyncBaseApi") as mock_http_class:
            mock_http_client = AsyncMock()
            mock_http_class.return_value = mock_http_client
            # Первые четыре успешны, пятый падает
            mock_http_client.get = AsyncMock(
                side_effect=[success_response, success_response, success_response, success_response, error_response]
            )

            # Act & Assert
            with pytest.raises(CheckFormException) as excinfo:
                await auth_service.check_portal()

            # Проверяем сообщение об ошибке
            error_message = str(excinfo.value)
            assert "Портал Битрикс недоступен" in error_message
            assert "api/lkp/checkForm.php" in error_message

            # Проверяем fail-fast: все пять эндпоинтов были вызваны
            assert mock_http_client.get.call_count == 5

    @pytest.mark.asyncio
    async def test_check_portal_connection_exception(self, auth_service: AuthService):
        """Тест обработки исключений соединения."""
        # Arrange
        with patch("core.api.apps.auth.service_v1.AsyncBaseApi") as mock_http_class:
            mock_http_client = AsyncMock()
            mock_http_class.return_value = mock_http_client
            # Исключение соединения на первом эндпоинте
            mock_http_client.get = AsyncMock(side_effect=ConnectionError("Connection refused"))

            # Act & Assert
            with pytest.raises(WaresGroupsException) as excinfo:
                await auth_service.check_portal()

            # Проверяем сообщение об ошибке
            error_message = str(excinfo.value)
            assert "Портал Битрикс недоступен" in error_message
            assert "api/lkp/waresGroups.php" in error_message

            # Проверяем fail-fast: только один эндпоинт был вызван
            assert mock_http_client.get.call_count == 1

    @pytest.mark.asyncio
    async def test_check_portal_none_response(self, auth_service: AuthService):
        """Тест обработки пустого ответа."""
        # Arrange
        with patch("core.api.apps.auth.service_v1.AsyncBaseApi") as mock_http_class:
            mock_http_client = AsyncMock()
            mock_http_class.return_value = mock_http_client
            # Пустой ответ
            mock_http_client.get = AsyncMock(return_value=None)

            # Act & Assert
            with pytest.raises(WaresGroupsException) as excinfo:
                await auth_service.check_portal()

            # Проверяем сообщение об ошибке
            error_message = str(excinfo.value)
            assert "Портал Битрикс недоступен" in error_message
            assert "api/lkp/waresGroups.php" in error_message

    @pytest.mark.asyncio
    async def test_check_portal_malformed_response(self, auth_service: AuthService):
        """Тест обработки некорректного ответа."""
        # Arrange
        malformed_response = {"invalid": "response"}  # Нет status_code

        with patch("core.api.apps.auth.service_v1.AsyncBaseApi") as mock_http_class:
            mock_http_client = AsyncMock()
            mock_http_class.return_value = mock_http_client
            mock_http_client.get = AsyncMock(return_value=malformed_response)

            # Act & Assert
            with pytest.raises(WaresGroupsException) as excinfo:
                await auth_service.check_portal()

            # Проверяем сообщение об ошибке
            error_message = str(excinfo.value)
            assert "Портал Битрикс недоступен" in error_message
            assert "api/lkp/waresGroups.php" in error_message

    @pytest.mark.asyncio
    async def test_check_portal_http_status_not_200(self, auth_service: AuthService):
        """Тест различных HTTP статус кодов (не 200)."""
        # Arrange
        http_statuses = [400, 401, 403, 404, 500, 502, 503]

        for status_code in http_statuses:
            error_response = {"status_code": status_code, "body": {"error": f"HTTP {status_code}"}}

            with patch("core.api.apps.auth.service_v1.AsyncBaseApi") as mock_http_class:
                mock_http_client = AsyncMock()
                mock_http_class.return_value = mock_http_client
                mock_http_client.get = AsyncMock(return_value=error_response)

                # Act & Assert
                with pytest.raises(WaresGroupsException) as excinfo:
                    await auth_service.check_portal()

                # Проверяем сообщение об ошибке
                error_message = str(excinfo.value)
                assert "Портал Битрикс недоступен" in error_message
                assert "api/lkp/waresGroups.php" in error_message

    @pytest.mark.asyncio
    async def test_check_portal_url_construction(self, auth_service: AuthService):
        """Тест правильности формирования URL."""
        # Arrange
        success_response = {"status_code": 200, "body": {"data": "ok"}}

        with (
            patch("core.api.apps.auth.service_v1.AsyncBaseApi") as mock_http_class,
            patch("core.api.apps.auth.service_v1.LKP_CORPORTAL_URL", "https://test-portal.com/"),
        ):

            mock_http_client = AsyncMock()
            mock_http_class.return_value = mock_http_client
            mock_http_client.get = AsyncMock(return_value=success_response)

            # Act
            await auth_service.check_portal()

            # Assert
            calls = mock_http_client.get.call_args_list
            expected_urls = [
                "https://test-portal.com/api/lkp/waresGroups.php",
                "https://test-portal.com/api/lkp/registrationSupplier.php",
                "https://test-portal.com/api/lkp/formSupplier.php",
                "https://test-portal.com/api/lkp/checkSupplier.php",
                "https://test-portal.com/api/lkp/checkForm.php",
            ]

            for i, expected_url in enumerate(expected_urls):
                actual_url = calls[i][0][0]
                assert actual_url == expected_url
