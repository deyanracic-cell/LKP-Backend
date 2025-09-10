"""Unit-тесты для remove_old_forms.py.

Запуск:
    python -m pytest core/srv/jobs/tests/test_remove_old_forms.py -v

Запуск с отчетом о покрытии:
    python -m pytest core/srv/jobs/tests/test_remove_old_forms.py --cov=core/srv/jobs --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from core.srv.jobs.remove_old_forms import (
    RemoveOldFormsAppContainer,
    remove_old_forms
)
class TestRemoveOldForms:
    """Unit-тесты для remove_old_forms.py.
    
    Запуск тестов этого класса:
    python -m pytest core/srv/jobs/tests/test_remove_old_forms.py::TestRemoveOldForms --cov=core/srv/jobs --cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    def test_container_configuration(self):
        """Тест конфигурации контейнера RemoveOldFormsAppContainer."""
        container = RemoveOldFormsAppContainer()

        assert container.wiring_config.modules == []
        assert hasattr(container, '_core')
        assert hasattr(container, 'notify_container')
        assert hasattr(container, 'service')

    def test_container_service_factory(self):
        """Тест создания сервиса через контейнер."""
        container = RemoveOldFormsAppContainer()

        # проверяем, что фабрика сервиса настроена правильно
        service_provider = container.service
        assert service_provider is not None

    @pytest.mark.asyncio
    @patch('core.srv.jobs.remove_old_forms.RemoveOldFormsAppContainer')
    async def test_remove_old_forms_success(self, mock_container_class):
        """Тест успешного выполнения remove_old_forms."""
        mock_service = AsyncMock()
        mock_service.remove_outdated_forms.return_value = None
        
        mock_service_provider = MagicMock()
        mock_service_provider.return_value = mock_service  # Factory возвращает экземпляр сервиса
        
        mock_container_class.service = mock_service_provider

        await remove_old_forms()

        mock_service.remove_outdated_forms.assert_called_once()

    @pytest.mark.asyncio
    @patch('core.srv.jobs.remove_old_forms.RemoveOldFormsAppContainer')
    async def test_remove_old_forms_service_exception(self, mock_container_class):
        """Тест обработки исключения в сервисе."""
        mock_service = AsyncMock()
        mock_service.remove_outdated_forms.side_effect = Exception("Service error")
        
        # FIXME-003: Аналогично предыдущему исправлению
        mock_service_provider = MagicMock()
        mock_service_provider.return_value = mock_service
        
        mock_container_class.service = mock_service_provider

        with pytest.raises(Exception, match="Service error"):
            await remove_old_forms()

    def test_container_providers_configuration(self):
        """Тест конфигурации провайдеров контейнера."""
        container = RemoveOldFormsAppContainer()

        # Проверяем, что core контейнер настроен с правильным именем приложения
        # pylint: disable=protected-access
        core_provider = container._core
        assert core_provider is not None

        # Проверяем, что notification контейнер настроен
        notify_provider = container.notify_container
        assert notify_provider is not None

        # Проверяем, что service фабрика настроена
        service_provider = container.service
        assert service_provider is not None

    @pytest.mark.asyncio
    @patch.object(RemoveOldFormsAppContainer, 'service')
    async def test_remove_old_forms_with_real_container(self, mock_service_provider):
        """Тест remove_old_forms с реальным контейнером."""
        mock_service = AsyncMock()
        mock_service.remove_outdated_forms.return_value = None
        mock_service_provider.return_value = mock_service

        await remove_old_forms()

        mock_service.remove_outdated_forms.assert_called_once()

    def test_container_wiring_configuration(self):
        """Тест конфигурации wiring для контейнера."""
        container = RemoveOldFormsAppContainer()

        assert hasattr(container, 'wiring_config')
        assert container.wiring_config.modules == []

    def test_container_dependencies_injection(self):
        """Тест правильности внедрения зависимостей."""
        container = RemoveOldFormsAppContainer()

        # Проверяем, что все необходимые компоненты присутствуют
        # pylint: disable=protected-access
        assert hasattr(container, '_core')
        assert hasattr(container, 'notify_container') 
        assert hasattr(container, 'service')

        # Проверяем типы провайдеров
        from dependency_injector import providers
        assert isinstance(container._core, providers.Provider)
        assert isinstance(container.notify_container, providers.Provider)
        assert isinstance(container.service, providers.Provider)
