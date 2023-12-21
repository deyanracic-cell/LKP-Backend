from dependency_injector import containers, providers
from core.api.apps.comm.service_v1 import CommService
from core.srv.services.client_1c.containers import Client1cContainer


class CommContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Comm"""

    wiring_config = containers.WiringConfiguration(modules=[
        ".routes",
        "core.admin_panel.registration",
    ])

    _client1c_container = providers.Container(
        Client1cContainer
    )

    comm_service = providers.Factory(
        CommService,
        client1c_container=_client1c_container
    )
