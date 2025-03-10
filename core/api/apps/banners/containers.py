from dependency_injector import containers, providers

from core.api.apps.banners.service_v1 import BannersService, ReportService
from core.srv.config import LKP_CORPORTAL_AUTHORIZATION
from core.srv.func.http_client import AsyncBaseApi
from core.srv.messages_log import MessagesLog
from core.srv.services.client_1c.containers import Client1cContainer
from core.srv.services.client_1c.services.client_1c import Client1cService


class BannersContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Banners"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    banners_service = providers.Factory(BannersService)


class ReportContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Report"""

    wiring_config = containers.WiringConfiguration(
        modules=[
            ".routes",
            "core.api.apps.auth.routes",
        ]
    )
    _client1c_container = providers.Container(Client1cContainer)

    _client_corportal = providers.Factory(
        Client1cService,
        authorization=f"Basic {LKP_CORPORTAL_AUTHORIZATION}",
        api_client=AsyncBaseApi(),
        logger=MessagesLog(),
    )

    report_service = providers.Factory(
        ReportService,
        client1c_container=_client1c_container,
        client_corportal_container=_client_corportal,
    )
