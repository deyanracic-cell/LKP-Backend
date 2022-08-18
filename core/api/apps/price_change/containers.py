from dependency_injector import containers, providers
from core.api.apps.price_change.service_vTEST import PriceChangeService as PriceChangeServiceTEST
from core.api.apps.price_change.service_v1 import PriceChangeService
from core.srv.services.client_1c.containers import Client1cContainer


class PriceChangeContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения PriceChange"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _client1c_container = providers.Container(
        Client1cContainer
    )

    price_change_service = providers.Factory(
        PriceChangeService,
        client1c_container=_client1c_container
    )

    price_change_service_test = providers.Factory(
        PriceChangeServiceTEST,
        client1c_container=_client1c_container
    )