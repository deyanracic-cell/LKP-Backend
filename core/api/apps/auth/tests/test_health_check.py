"""Тесты для метода health_check сервиса авторизации.

Запуск:
    python -m pytest core/api/apps/auth/tests/test_health_check.py -v

Запуск с отчетом о покрытии:
    python run_tests.py core/api/apps/auth/tests/test_health_check.py
"""

from unittest.mock import AsyncMock

import pytest

from core.api.apps.auth.service_v1 import AuthService
from core.srv.services.client_1c.services.client_1c import MethodResult


class TestHealthCheck:
    """Тесты для метода health_check сервиса авторизации.

    Запуск тестов этого класса:
    python -m pytest core/api/apps/auth/tests/test_health_check.py --cov=core --cov-report=html \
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

    @pytest.mark.asyncio
    async def test_health_check_all_services_ok(self, auth_service):
        """Тест health check когда все сервисы работают нормально."""
        # Arrange
        services_response = {"data": "ok"}
        cities_response = {"data": "ok"}

        auth_service._client1C.get = AsyncMock(side_effect=[services_response, cities_response])

        # Act
        result = await auth_service.health_check()

        # Assert
        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "ok"
        assert result["cities_status"] == "ok"
        assert result["overall_status"] == "ok"

        # Проверяем, что были вызваны правильные URL
        expected_calls = auth_service._client1C.get.call_args_list
        assert len(expected_calls) == 2

        # Проверяем первый вызов (services)
        first_call_args = expected_calls[0][0]
        assert "core/services" in first_call_args[0]
        assert first_call_args[1] == MethodResult.Data

        # Проверяем второй вызов (cities)
        second_call_args = expected_calls[1][0]
        assert "core/cities" in second_call_args[0]
        assert second_call_args[1] == MethodResult.Data

    @pytest.mark.asyncio
    async def test_health_check_services_error(self, auth_service):
        """Тест health check когда сервис services недоступен."""
        # Arrange
        services_response = {"error": True, "messages": ["Service unavailable"]}
        cities_response = {"data": "ok"}

        auth_service._client1C.get = AsyncMock(side_effect=[services_response, cities_response])

        # Act
        result = await auth_service.health_check()

        # Assert
        assert result["services_status"] == "error"
        assert result["cities_status"] == "ok"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_cities_error(self, auth_service):
        """Тест health check когда сервис cities недоступен."""
        # Arrange
        services_response = {"data": "ok"}
        cities_response = {"error": True, "messages": ["Cities service unavailable"]}

        auth_service._client1C.get = AsyncMock(side_effect=[services_response, cities_response])

        # Act
        result = await auth_service.health_check()

        # Assert
        assert result["services_status"] == "ok"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_both_services_error(self, auth_service):
        """Тест health check когда оба сервиса недоступны."""
        # Arrange
        services_response = {"error": True}
        cities_response = {"error": True}

        auth_service._client1C.get = AsyncMock(side_effect=[services_response, cities_response])

        # Act
        result = await auth_service.health_check()

        # Assert
        assert result["services_status"] == "error"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_services_exception(self, auth_service):
        """Тест health check когда происходит исключение при вызове services."""
        # Arrange
        cities_response = {"data": "ok"}

        auth_service._client1C.get = AsyncMock(side_effect=[Exception("Connection failed"), cities_response])

        # Act
        result = await auth_service.health_check()

        # Assert
        assert result["services_status"] == "error"
        assert result["cities_status"] == "ok"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_cities_exception(self, auth_service):
        """Тест health check когда происходит исключение при вызове cities."""
        # Arrange
        services_response = {"data": "ok"}

        auth_service._client1C.get = AsyncMock(side_effect=[services_response, Exception("Connection failed")])

        # Act
        result = await auth_service.health_check()

        # Assert
        assert result["services_status"] == "ok"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_all_exceptions(self, auth_service):
        """Тест health check когда происходят исключения для всех сервисов."""
        # Arrange
        auth_service._client1C.get = AsyncMock(
            side_effect=[Exception("Services connection failed"), Exception("Cities connection failed")]
        )

        # Act
        result = await auth_service.health_check()

        # Assert
        assert result["services_status"] == "error"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_empty_response(self, auth_service):
        """Тест health check когда получен пустой ответ."""
        # Arrange
        auth_service._client1C.get = AsyncMock(side_effect=[None, None])

        # Act
        result = await auth_service.health_check()

        # Assert
        assert result["services_status"] == "error"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"
