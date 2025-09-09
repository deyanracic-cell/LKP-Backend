"""Тесты для контейнеров зависимостей авторизации.

Запуск:
    python -m pytest tests/unit/core/api/apps/auth/test_containers.py -v
"""

from unittest.mock import patch

from core.api.apps.auth.containers import AuthContainer
from core.api.apps.auth.service_v1 import AuthService
from core.base.test_base import BaseTestCase

# FIXME-008: Импорт Client1cService удалён — больше не используется после миграции на протоколы


class TestAuthContainer(BaseTestCase):
    """Тесты для контейнера авторизации.

    Запуск тестов этого класса:
    python -m pytest core/api/apps/auth/tests/test_containers.py --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
    """

    def test_auth_container_init(self):
        """Тест инициализации контейнера AuthContainer."""
        container = AuthContainer()

        assert container is not None
        assert hasattr(container, "auth_service")
        assert hasattr(container, "_core")
        assert hasattr(container, "_client1c_container")

    @patch("core.api.apps.auth.containers.UserMongoRepository")
    @patch("core.api.apps.auth.containers.SecurityAppContainer.user_security_service")
    def test_auth_service_factory(self, mock_security_service, mock_repo):
        """Тест фабрики auth_service в контейнере AuthContainer."""
        container = AuthContainer()

        service = container.auth_service()

        assert isinstance(service, AuthService)
        assert hasattr(service, "_user_repository")
        assert hasattr(service, "_user_security_service")
        assert hasattr(service, "_client1c_service")
