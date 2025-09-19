"""Тесты для метода health_check сервиса авторизации.

Запуск:
    python -m pytest core/api/apps/auth/tests/test_health_check.py -v

Запуск с отчетом о покрытии:
    python run_tests.py core/api/apps/auth/tests/test_health_check.py
"""

from unittest.mock import AsyncMock

import pytest

from core.api.apps.auth.service_v1 import AuthService


class TestHealthCheck:
    """Тесты для health check функциональности.

    Запуск тестов этого класса:
    python -m pytest core/api/apps/auth/tests/test_health_check.py::TestHealthCheck --cov=core --cov-report=term \
    --cov-report=html --cov-config=.coveragerc -v
    """

    @pytest.mark.asyncio
    async def test_health_check_all_services_ok(self, auth_service: AuthService, user):
        """Тест health check когда все сервисы работают нормально."""
        # Arrange
        services_response = {"data": "ok"}
        cities_response = {"data": "ok"}

        auth_service._client1C.get = AsyncMock(side_effect=[services_response, cities_response])

        # Act
        result = await auth_service.health_check(user=user)

        # Assert
        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "ok"
        assert result["cities_status"] == "ok"
        assert result["overall_status"] == "ok"

        # Проверяем что были вызваны правильные URL
        calls = auth_service._client1C.get.call_args_list
        assert len(calls) == 2
        assert f"core/services/{user.UUID}" in calls[0][0][0]
        assert "core/cities" in calls[1][0][0]

    @pytest.mark.asyncio
    async def test_health_check_services_error(self, auth_service: AuthService, user):
        """Тест health check когда сервис services недоступен."""
        # Arrange
        services_response = {"error": True, "messages": ["Service unavailable"]}
        cities_response = {"data": "ok"}

        auth_service._client1C.get = AsyncMock(side_effect=[services_response, cities_response])

        # Act
        result = await auth_service.health_check(user=user)

        # Assert
        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "error"
        assert result["cities_status"] == "ok"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_cities_error(self, auth_service: AuthService, user):
        """Тест health check когда сервис cities недоступен."""
        # Arrange
        services_response = {"data": "ok"}
        cities_response = {"error": True, "messages": ["Cities service unavailable"]}

        auth_service._client1C.get = AsyncMock(side_effect=[services_response, cities_response])

        # Act
        result = await auth_service.health_check(user=user)

        # Assert
        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "ok"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_both_services_error(self, auth_service: AuthService, user):
        """Тест health check когда оба сервиса недоступны."""
        # Arrange
        services_response = {"error": True}
        cities_response = {"error": True}

        auth_service._client1C.get = AsyncMock(side_effect=[services_response, cities_response])

        # Act
        result = await auth_service.health_check(user=user)

        # Assert
        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "error"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_services_exception(self, auth_service: AuthService, user):
        """Тест health check когда происходит исключение при вызове services."""
        # Arrange
        cities_response = {"data": "ok"}

        auth_service._client1C.get = AsyncMock(side_effect=[Exception("Connection failed"), cities_response])

        # Act
        result = await auth_service.health_check(user=user)

        # Assert
        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "error"
        assert result["cities_status"] == "ok"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_cities_exception(self, auth_service: AuthService, user):
        """Тест health check когда происходит исключение при вызове cities."""
        # Arrange
        services_response = {"data": "ok"}

        auth_service._client1C.get = AsyncMock(side_effect=[services_response, Exception("Connection failed")])

        # Act
        result = await auth_service.health_check(user=user)

        # Assert
        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "ok"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_all_exceptions(self, auth_service: AuthService, user):
        """Тест health check когда происходят исключения для всех сервисов."""
        # Arrange
        auth_service._client1C.get = AsyncMock(
            side_effect=[Exception("Services connection failed"), Exception("Cities connection failed")]
        )

        # Act
        result = await auth_service.health_check(user=user)

        # Assert
        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "error"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_empty_response(self, auth_service: AuthService, user):
        """Тест health check когда получен пустой ответ."""
        # Arrange
        auth_service._client1C.get = AsyncMock(side_effect=[None, None])

        # Act
        result = await auth_service.health_check(user=user)

        # Assert
        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "error"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_user_uuid_in_url(self, auth_service: AuthService, user):
        """Тест что UUID пользователя правильно подставляется в URL."""
        # Arrange
        services_response = {"data": "ok"}
        cities_response = {"data": "ok"}

        auth_service._client1C.get = AsyncMock(side_effect=[services_response, cities_response])

        # Act
        await auth_service.health_check(user=user)

        # Assert
        calls = auth_service._client1C.get.call_args_list
        services_url = calls[0][0][0]
        assert user.UUID in services_url
        assert "core/services" in services_url
