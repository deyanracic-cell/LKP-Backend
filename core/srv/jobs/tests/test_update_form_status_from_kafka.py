"""Unit-тесты для update_form_status_from_kafka.py.

Запуск:
    python -m pytest core/srv/jobs/tests/test_update_form_status_from_kafka.py -v

Запуск с отчетом о покрытии:
    python -m pytest core/srv/jobs/tests/test_update_form_status_from_kafka.py --cov=core/srv/jobs --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from core.srv.jobs.update_form_status_from_kafka import (
    UpdateFormStatusAppContainer,
    update_form_status_from_kafka
)
class TestUpdateFormStatusFromKafka:
    """Unit-тесты для update_form_status_from_kafka.py.
    
    Запуск тестов этого класса:
    python -m pytest core/srv/jobs/tests/test_update_form_status_from_kafka.py::TestUpdateFormStatusFromKafka --cov=core/srv/jobs --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    def test_container_configuration(self):
        """Тест конфигурации контейнера UpdateFormStatusAppContainer."""
        container = UpdateFormStatusAppContainer()

        assert container.wiring_config.modules == []
        assert hasattr(container, '_core')
        assert hasattr(container, 'kafka_container')
        assert hasattr(container, 'notify_container')
        assert hasattr(container, 'service')

    def test_container_service_factory(self):
        """Тест создания сервиса через контейнер."""
        container = UpdateFormStatusAppContainer()

        service_provider = container.service
        assert service_provider is not None

    @pytest.mark.asyncio
    @patch('core.srv.jobs.update_form_status_from_kafka.UpdateFormStatusAppContainer')
    async def test_update_form_status_from_kafka_success(self, mock_container_class):
        """Тест успешного выполнения update_form_status_from_kafka."""
        mock_service = AsyncMock()
        mock_service.update_status_from_kafka.return_value = None
        
        mock_service_provider = MagicMock()
        mock_service_provider.return_value = mock_service
        mock_container_class.service = mock_service_provider

        await update_form_status_from_kafka()

        mock_service.update_status_from_kafka.assert_called_once()

    @pytest.mark.asyncio
    @patch('core.srv.jobs.update_form_status_from_kafka.UpdateFormStatusAppContainer')
    async def test_update_form_status_from_kafka_service_exception(self, mock_container_class):
        """Тест обработки исключения в сервисе."""
        mock_service = AsyncMock()
        mock_service.update_status_from_kafka.side_effect = Exception("Kafka connection error")
        
        mock_service_provider = MagicMock()
        mock_service_provider.return_value = mock_service
        mock_container_class.service = mock_service_provider

        with pytest.raises(Exception, match="Kafka connection error"):
            await update_form_status_from_kafka()

    def test_container_providers_configuration(self):
        """Тест конфигурации провайдеров контейнера."""
        container = UpdateFormStatusAppContainer()

        # Проверяем core контейнер
        # pylint: disable=protected-access
        core_provider = container._core
        assert core_provider is not None

        # Проверяем kafka контейнер
        kafka_provider = container.kafka_container
        assert kafka_provider is not None

        # Проверяем notification контейнер
        notify_provider = container.notify_container
        assert notify_provider is not None

        # Проверяем service фабрику
        service_provider = container.service
        assert service_provider is not None

    @pytest.mark.asyncio
    @patch.object(UpdateFormStatusAppContainer, 'service')
    async def test_update_form_status_from_kafka_with_real_container(self, mock_service_provider):
        """Тест update_form_status_from_kafka с реальным контейнером."""
        mock_service = AsyncMock()
        mock_service.update_status_from_kafka.return_value = None
        mock_service_provider.return_value = mock_service

        await update_form_status_from_kafka()

        mock_service.update_status_from_kafka.assert_called_once()

    def test_container_dependencies_injection(self):
        """Тест правильности внедрения зависимостей."""
        container = UpdateFormStatusAppContainer()

        from dependency_injector import providers
        
        # Проверяем типы провайдеров
        # pylint: disable=protected-access
        assert isinstance(container._core, providers.Provider)
        assert isinstance(container.kafka_container, providers.Provider)
        assert isinstance(container.notify_container, providers.Provider)
        assert isinstance(container.service, providers.Provider)

    def test_container_wiring_configuration(self):
        """Тест конфигурации wiring для контейнера."""
        container = UpdateFormStatusAppContainer()

        assert hasattr(container, 'wiring_config')
        assert container.wiring_config.modules == []

    @pytest.mark.asyncio
    @patch('core.srv.jobs.update_form_status_from_kafka.UpdateFormStatusAppContainer')
    async def test_update_form_status_from_kafka_return_value(self, mock_container_class):
        """Тест возвращаемого значения функции."""
        mock_service = AsyncMock()
        mock_service.update_status_from_kafka.return_value = None
        
        # FIXME-012: Аналогично предыдущим FIXME
        mock_service_provider = MagicMock()
        mock_service_provider.return_value = mock_service
        mock_container_class.service = mock_service_provider

        result = await update_form_status_from_kafka()

        assert result is None
        mock_service.update_status_from_kafka.assert_called_once()

    def test_function_signature(self):
        """Тест сигнатуры функции update_form_status_from_kafka."""
        import inspect

        signature = inspect.signature(update_form_status_from_kafka)
        
        # Проверяем, что функция не принимает параметров
        assert len(signature.parameters) == 0
        
        # Проверяем, что функция асинхронная
        assert inspect.iscoroutinefunction(update_form_status_from_kafka)
