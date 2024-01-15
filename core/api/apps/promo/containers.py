from dependency_injector import containers, providers
from core.api.apps.promo.service_v1 import PromoService
from core.srv.services.client_1c.containers import Client1cContainer


class PromoContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Promo"""

    wiring_config = containers.WiringConfiguration(
        modules=[
            ".routes",
            "core.api.apps.auth.routes"]
    )

    _client1c_container = providers.Container(
        Client1cContainer
    )

    promo_service = providers.Factory(
        PromoService,
        client1c_container=_client1c_container
    )