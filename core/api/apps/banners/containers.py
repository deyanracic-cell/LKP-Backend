from dependency_injector import containers, providers

from core.api.apps.banners.service_v1 import BannersService, ReportService
from core.srv.services.client_1c.containers import Client1cContainer


class BannersContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Banners"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    banners_service = providers.Factory(BannersService)


class ReportContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Report"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _client1c_container = providers.Container(Client1cContainer)

    report_service = providers.Factory(
        ReportService,
        client1c_container=_client1c_container,
    )
