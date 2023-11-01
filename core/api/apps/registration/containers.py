from dependency_injector import containers, providers

from core.api.apps.comm.service_v1 import CommService
from core.api.apps.registration.service_v1 import RegistrationService
from core.srv.config import LKP_AUTHORIZATION
from core.srv.func.http_client import AsyncBaseApi
from core.srv.messages_log import MessagesLog
from core.srv.services.client_1c.containers import Client1cContainer
from core.srv.services.client_1c.services.client_1c import Client1cService
from core.srv.services.core.containers.core import ServiceCoreContainer


class RegistrationContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Registration"""

    wiring_config = containers.WiringConfiguration(modules=[
        ".routes",
        # "core.srv.security.dependencies",
        # "core.srv.login_redirect",
        # "core.srv.func.func",
    ])

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Security")
    )

    _client1c_container = providers.Container(
        Client1cContainer
    )

    common_service = providers.Factory(
        CommService,
        client1c_container=_client1c_container
    )

    registration_service = providers.Factory(
        RegistrationService,
        client1c_container=_client1c_container
    )
