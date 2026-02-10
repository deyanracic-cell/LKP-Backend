"""
Unit-тесты для контейнера DI Politics

Запуск тестов:
python -m pytest core/api/apps/politics/tests/test_containers.py --cov=core.api.apps.politics.containers \
--cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

from core.api.apps.politics.containers import PoliticsContainer
from core.api.apps.politics.service_v1 import PoliticsService


class TestPoliticsContainer:
    """
    Тесты для PoliticsContainer

    Запуск тестов этого класса:
    python -m pytest core/api/apps/politics/tests/test_containers.py::TestPoliticsContainer \
    --cov=core.api.apps.politics.containers --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    def test_container_creation(self):
        """Тест создания контейнера PoliticsContainer"""
        # Arrange & Act
        container = PoliticsContainer()

        # Assert
        assert container is not None
        assert hasattr(container, "politics_service")

    def test_container_provides_politics_service(self):
        """Тест, что контейнер предоставляет PoliticsService"""
        # Arrange
        container = PoliticsContainer()

        # Act
        service = container.politics_service()

        # Assert
        assert isinstance(service, PoliticsService)

    def test_container_politics_service_is_factory(self):
        """Тест, что politics_service - это фабрика (каждый раз новый экземпляр)"""
        # Arrange
        container = PoliticsContainer()

        # Act
        service1 = container.politics_service()
        service2 = container.politics_service()

        # Assert
        assert isinstance(service1, PoliticsService)
        assert isinstance(service2, PoliticsService)
        assert service1 is not service2  # разные экземпляры

    def test_container_wiring_config(self):
        """Тест конфигурации wiring контейнера"""
        # Arrange
        container = PoliticsContainer()

        # Act
        wiring_config = container.wiring_config

        # Assert
        assert wiring_config is not None
        assert ".routes" in wiring_config.modules

    def test_container_reset(self):
        """Тест сброса контейнера"""
        # Arrange
        container = PoliticsContainer()
        service1 = container.politics_service()

        # Act
        container.reset_singletons()  # хотя politics_service - фабрика, не singleton
        service2 = container.politics_service()

        # Assert
        assert isinstance(service1, PoliticsService)
        assert isinstance(service2, PoliticsService)
        # Оба должны быть рабочими экземплярами
