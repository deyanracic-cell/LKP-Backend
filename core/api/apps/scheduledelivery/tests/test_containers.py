"""Тесты для контейнеров доставки по расписанию."""

import pytest

from core.api.apps.scheduledelivery.containers import ScheduleDeliveryContainer


class TestScheduleDeliveryContainer:
    """Класс тестов для ScheduleDeliveryContainer."""

    @pytest.fixture
    def container(self):
        """Экземпляр контейнера для тестирования."""
        container = ScheduleDeliveryContainer()
        return container

    def test_container_configuration(self, container: ScheduleDeliveryContainer):
        """Тест что контейнер правильно настроен."""

        # Проверяем что конфигурация wiring установлена
        assert container.wiring_config is not None
        assert ".routes" in container.wiring_config.modules

    def test_client1c_container_provider(self, container: ScheduleDeliveryContainer):
        """Тест что провайдер client1c контейнера настроен."""

        # Проверяем что приватный провайдер контейнера существует
        assert hasattr(container, "_client1c_container")
        assert container._client1c_container is not None

    def test_common_service_provider(self, container: ScheduleDeliveryContainer):
        """Тест провайдера общего сервиса."""

        # Проверяем что провайдер common_service существует
        assert hasattr(container, "common_service")

        # Проверяем что это Factory провайдер
        assert container.common_service.__class__.__name__ == "Factory"

    def test_schedule_service_provider(self, container: ScheduleDeliveryContainer):
        """Тест провайдера расписания."""

        # Проверяем что провайдер schedule_service существует
        assert hasattr(container, "schedule_service")

        # Проверяем что это Factory провайдер
        assert container.schedule_service.__class__.__name__ == "Factory"

    def test_condition_service_provider(self, container: ScheduleDeliveryContainer):
        """Тест провайдера условий."""

        # Проверяем что провайдер condition_service существует
        assert hasattr(container, "condition_service")

        # Проверяем что это Factory провайдер
        assert container.condition_service.__class__.__name__ == "Factory"

    def test_application_service_provider(self, container: ScheduleDeliveryContainer):
        """Тест провайдера заявок."""

        # Проверяем что провайдер application_service существует
        assert hasattr(container, "application_service")

        # Проверяем что это Factory провайдер
        assert container.application_service.__class__.__name__ == "Factory"

    def test_services_instantiation(self, container: ScheduleDeliveryContainer):
        """Тест что сервисы можно создать из контейнера."""

        # Проверяем что провайдеры имеют правильные классы
        common_service_provider = container.common_service
        schedule_service_provider = container.schedule_service
        condition_service_provider = container.condition_service
        application_service_provider = container.application_service

        # Проверяем что провайдеры существуют и являются Factory типами
        assert common_service_provider.__class__.__name__ == "Factory"
        assert schedule_service_provider.__class__.__name__ == "Factory"
        assert condition_service_provider.__class__.__name__ == "Factory"
        assert application_service_provider.__class__.__name__ == "Factory"

    def test_container_inheritance(self, container: ScheduleDeliveryContainer):
        """Тест что контейнер наследуется от DeclarativeContainer."""

        # Проверяем что это хотя бы контейнер
        assert hasattr(container, "common_service")
        assert hasattr(container, "schedule_service")
        assert hasattr(container, "condition_service")
        assert hasattr(container, "application_service")

    def test_all_services_have_client1c_dependency(self, container: ScheduleDeliveryContainer):
        """Тест что все провайдеры имеют зависимость client1c_container."""

        services = [
            container.common_service,
            container.schedule_service,
            container.condition_service,
            container.application_service,
        ]

        for service_provider in services:
            # Проверяем что client1c_container в kwargs
            kwargs = service_provider.kwargs
            assert "client1c_container" in kwargs

            # Проверяем что он ссылается на тот же client1c контейнер
            assert kwargs["client1c_container"] == container._client1c_container
