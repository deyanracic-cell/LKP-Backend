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
        services_response = {"data": "ok"}
        cities_response = {"data": "ok"}

        auth_service._client1c_service.get_user_services.return_value = services_response
        auth_service._client1c_service.get_cities.return_value = cities_response

        result = await auth_service.health_check(user=user)
        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "ok"
        assert result["cities_status"] == "ok"
        assert result["overall_status"] == "ok"

        # Проверяем что были вызваны правильные методы
        auth_service._client1c_service.get_user_services.assert_called_once_with(user.UUID)
        auth_service._client1c_service.get_cities.assert_called_once()

    @pytest.mark.asyncio
    async def test_health_check_services_error(self, auth_service: AuthService, user):
        """Тест health check когда сервис services недоступен."""

        services_response = {"error": True, "messages": ["Service unavailable"]}
        cities_response = {"data": "ok"}

        auth_service._client1c_service.get_user_services.return_value = services_response
        auth_service._client1c_service.get_cities.return_value = cities_response

        result = await auth_service.health_check(user=user)

        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "error"
        assert result["cities_status"] == "ok"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_cities_error(self, auth_service: AuthService, user):
        """Тест health check когда сервис cities недоступен."""

        services_response = {"data": "ok"}
        cities_response = {"error": True, "messages": ["Cities service unavailable"]}

        auth_service._client1c_service.get_user_services.return_value = services_response
        auth_service._client1c_service.get_cities.return_value = cities_response

        result = await auth_service.health_check(user=user)

        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "ok"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_both_services_error(self, auth_service: AuthService, user):
        """Тест health check когда оба сервиса недоступны."""

        services_response = {"error": True}
        cities_response = {"error": True}

        auth_service._client1c_service.get = AsyncMock(side_effect=[services_response, cities_response])

        result = await auth_service.health_check(user=user)

        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "error"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_services_exception(self, auth_service: AuthService, user):
        """Тест health check когда происходит исключение при вызове services."""

        cities_response = {"data": "ok"}

        auth_service._client1c_service.get_user_services.side_effect = Exception("Connection failed")
        auth_service._client1c_service.get_cities.return_value = cities_response

        result = await auth_service.health_check(user=user)

        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "error"
        assert result["cities_status"] == "ok"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_cities_exception(self, auth_service: AuthService, user):
        """Тест health check когда происходит исключение при вызове cities."""

        services_response = {"data": "ok"}

        auth_service._client1c_service.get_user_services.return_value = services_response
        auth_service._client1c_service.get_cities.side_effect = Exception("Connection failed")

        result = await auth_service.health_check(user=user)

        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "ok"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_all_exceptions(self, auth_service: AuthService, user):
        """Тест health check когда происходят исключения для всех сервисов."""

        auth_service._client1c_service.get = AsyncMock(
            side_effect=[Exception("Services connection failed"), Exception("Cities connection failed")]
        )

        result = await auth_service.health_check(user=user)

        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "error"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_empty_response(self, auth_service: AuthService, user):
        """Тест health check когда получен пустой ответ."""

        auth_service._client1c_service.get = AsyncMock(side_effect=[None, None])

        result = await auth_service.health_check(user=user)

        assert result is not None
        assert isinstance(result, dict)
        assert result["services_status"] == "error"
        assert result["cities_status"] == "error"
        assert result["overall_status"] == "error"

    @pytest.mark.asyncio
    async def test_health_check_user_uuid_in_url(self, auth_service: AuthService, user):
        """Тест что UUID пользователя правильно передается в вызовы."""

        services_response = {"data": "ok"}
        cities_response = {"data": "ok"}

        auth_service._client1c_service.get_user_services.return_value = services_response
        auth_service._client1c_service.get_cities.return_value = cities_response

        await auth_service.health_check(user=user)

        # Проверяем что get_user_services был вызван с UUID пользователя
        auth_service._client1c_service.get_user_services.assert_called_once_with(user.UUID)
        auth_service._client1c_service.get_cities.assert_called_once()
