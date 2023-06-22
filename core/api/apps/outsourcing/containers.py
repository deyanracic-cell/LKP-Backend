from dependency_injector import containers, providers
from core.api.apps.outsourcing.service_vTEST import OutsourcingServiceTEST
from core.api.apps.outsourcing.service_v1 import OutsourcingService
from core.srv.services.client_1c.containers import Client1cContainer


class OutsourcingContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Outsourcing"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _client1c_container = providers.Container(
        Client1cContainer
    )

    outsourcing_service = providers.Factory(
        OutsourcingService,
        client1c_container=_client1c_container
    )

    outsourcing_service_test = providers.Factory(
        OutsourcingServiceTEST,
        client1c_container=_client1c_container
    )