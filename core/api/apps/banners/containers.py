from dependency_injector import containers, providers

from core.api.apps.banners.service_v1 import BannersService, ReportService
from core.srv.services.external_services_container import ExternalServicesContainer


class BannersContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Banners"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    banners_service = providers.Factory(BannersService)


class ReportContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Report"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _external_services = providers.Container(ExternalServicesContainer)

    report_service = providers.Factory(
        ReportService,
        _client1c=_external_services.client1c_service,
    )
