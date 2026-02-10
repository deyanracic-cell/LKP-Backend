"""Тесты для CommContainer."""

from core.api.apps.comm.containers import CommContainer
from core.api.apps.comm.service_v1 import CommService

_COMM_PROTOCOL_METHODS = (
    "get_available_stores",
    "get_user_segments",
    "get_user_suppliers",
    "get_stores",
    "get_segments",
    "get_wares_groups",
    "get_available_segments",
    "get_available_producers",
    "get_endpoint",
    "get_supplier_wares_groups",
)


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
        assert service._client1C is not None
        assert service._user_repository is not None

    def test_comm_service_client_implements_protocol(self) -> None:
        """Проверка, что инжектируемый 1C клиент реализует Client1cProtocol.

        Предотвращает регрессию: при подмене контейнера на Client1cContainer.service
        (низкоуровневый Client1cService без get_available_stores и т.д.) тест упадёт.
        """
        container = CommContainer()
        service = container.comm_service()
        client = service._client1C

        for method in _COMM_PROTOCOL_METHODS:
            assert hasattr(client, method), (
                f"Injected client must implement Client1cProtocol method {method!r}. "
                "Use ExternalServicesContainer.client1c_service (Client1cBusinessService), "
                "not Client1cContainer.service (Client1cService)."
            )
