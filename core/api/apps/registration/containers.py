from dependency_injector import containers, providers

from core.api.apps.comm.service_v1 import CommService
from core.api.apps.registration.service_v1 import RegistrationService
from core.srv.config import LKP_AUTHORIZATION, LKP_CORPORTAL_AUTHORIZATION
from core.srv.db.repositories.users import UserMongoRepository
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
        _client1C=Client1cContainer.service,
        _user_repository=providers.Singleton(UserMongoRepository),
    )

    _client_corportal = providers.Factory(
        Client1cService,
        authorization=f'Basic {LKP_CORPORTAL_AUTHORIZATION}',
        api_client=AsyncBaseApi(),
        logger=MessagesLog()
    )

    registration_service = providers.Factory(
        RegistrationService,
        client1c_container=_client1c_container,
        client_corportal_container=_client_corportal
    )
