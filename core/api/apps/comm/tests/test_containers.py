"""Тесты для CommContainer."""

from core.api.apps.comm.containers import CommContainer
from core.api.apps.comm.service_v1 import CommService


class TestCommContainer:
    """Тесты для внедрения зависимостей CommContainer."""

    def test_comm_service_creation(self) -> None:
        """Тест создания CommService через контейнер.

        Проверяет, что контейнер внедрения зависимостей правильно
        создает все зависимости для CommService.
        """
        container = CommContainer()
        service = container.comm_service()

        assert isinstance(service, CommService)
        assert service._client1c is not None
        assert service._user_repository is not None
