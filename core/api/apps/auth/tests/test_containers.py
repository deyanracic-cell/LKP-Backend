"""Тесты для контейнеров зависимостей авторизации.

Запуск:
    python -m pytest tests/unit/core/api/apps/auth/test_containers.py -v
"""

from unittest.mock import patch

from core.api.apps.auth.containers import AuthContainer
from core.api.apps.auth.service_v1 import AuthService
from core.base.test_base import BaseTestCase
from core.srv.services.client_1c.services.client_1c import Client1cService


class TestAuthContainer(BaseTestCase):
    """Тесты для контейнера авторизации.

    Запуск тестов этого класса:
    python -m pytest core/api/apps/auth/tests/test_containers.py --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    def test_auth_container_init(self):
        """Тест инициализации контейнера AuthContainer."""
        # Act
        container = AuthContainer()

        # Assert
        assert container is not None
        assert hasattr(container, "auth_service")
        assert hasattr(container, "_client1C")
        assert hasattr(container, "_core")
        assert hasattr(container, "_client1c_container")

    @patch("core.api.apps.auth.containers.UserMongoRepository")
    @patch("core.api.apps.auth.containers.SecurityAppContainer.user_security_service")
    @patch("core.api.apps.auth.containers.Client1cService")
    def test_auth_service_factory(self, mock_client1c, mock_security_service, mock_repo):
        """Тест фабрики auth_service в контейнере AuthContainer."""
        # Arrange
        container = AuthContainer()

        # Act
        service = container.auth_service()

        # Assert
        assert isinstance(service, AuthService)
        assert hasattr(service, "_user_repository")
        assert hasattr(service, "_user_security_service")
        assert hasattr(service, "_client1C")

    def test_client1c_factory(self):
        """Тест фабрики _client1C в контейнере AuthContainer."""
        # Arrange
        container = AuthContainer()

        # Act
        client = container._client1C()

        # Assert
        assert isinstance(client, Client1cService)
