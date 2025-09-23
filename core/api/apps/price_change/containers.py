from dependency_injector import containers, providers

from core.api.apps.price_change.service_v1 import PriceChangeService
from core.api.apps.price_change.service_vTEST import PriceChangeService as PriceChangeServiceTEST
from core.srv.services.external_services_container import ExternalServicesContainer


class PriceChangeContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения PriceChange"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _external_services = providers.Container(ExternalServicesContainer)

    price_change_service = providers.Factory(PriceChangeService, client1c_service=_external_services.client1c_service)

    price_change_service_test = providers.Factory(
        PriceChangeServiceTEST, client1c_service=_external_services.client1c_service
    )
