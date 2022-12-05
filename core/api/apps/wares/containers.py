from dependency_injector import containers, providers
from core.api.apps.wares.service_vTEST import WaresServiceTEST
from core.api.apps.wares.service_v1 import WaresService
from core.srv.services.client_1c.containers import Client1cContainer


class WaresContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Wares"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _client1c_container = providers.Container(
        Client1cContainer
    )

    wares_service = providers.Factory(
        WaresService,
        client1c_container=_client1c_container
    )

    wares_service_test = providers.Factory(
        WaresServiceTEST,
        client1c_container=_client1c_container
    )