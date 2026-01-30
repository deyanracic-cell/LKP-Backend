from dependency_injector import containers, providers

from core.api.apps.promo.service_v1 import PromoService
from core.srv.services.client1c_lkp_api.containers import Client1cApiClientsContainer


class PromoContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Promo"""

    wiring_config = containers.WiringConfiguration(modules=[".routes", "core.api.apps.auth.routes"])

    _api_clients_container = providers.Container(Client1cApiClientsContainer)

    promo_service = providers.Factory(PromoService, promo_client=_api_clients_container.promo)
