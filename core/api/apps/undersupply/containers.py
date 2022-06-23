from dependency_injector import containers, providers
from core.api.apps.undersupply.service_v1 import UndersupplyService, PenaltyService
from core.srv.services.client_1c.containers import Client1cContainer


class UndersupplyContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Undersupply"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _client1c_container = providers.Container(
        Client1cContainer
    )

    undersupply_service = providers.Factory(
        UndersupplyService,
        client1c_container=_client1c_container
    )

    penalty_service = providers.Factory(
        PenaltyService,
        client1c_container=_client1c_container
    )
