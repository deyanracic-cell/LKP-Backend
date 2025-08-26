from dependency_injector import containers, providers

from core.api.apps.auth.service_v1 import AuthService
from core.srv.config import LKP_AUTHORIZATION, LKP_CORPORTAL_AUTHORIZATION
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.func.http_client import AsyncBaseApi
from core.srv.messages_log import MessagesLog
from core.srv.services.client_1c.containers import Client1cContainer
from core.srv.services.client_1c.services.client_1c import Client1cService
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.security.containers import SecurityAppContainer


class AuthContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Auth"""

    wiring_config = containers.WiringConfiguration(
        modules=[
            ".routes",
            "core.srv.security.dependencies",
            "core.srv.login_redirect",
            "core.srv.func.func",
            "core.api.apps.registration.routes",
        ]
    )

    _core = providers.Container(ServiceCoreContainer, app_name=providers.Object("Security"))

    _client1c_container = providers.Container(Client1cContainer)

    _client1C = providers.Factory(
        Client1cService,
        authorization=f"Basic {LKP_AUTHORIZATION}",
        api_client=AsyncBaseApi(),
        logger=MessagesLog(),
    )

    _client_corportal = providers.Factory(
        Client1cService,
        authorization=f"Basic {LKP_CORPORTAL_AUTHORIZATION}",
        api_client=AsyncBaseApi(),
        logger=MessagesLog(),
    )

    auth_service = providers.Factory(
        AuthService,
        _user_repository=providers.Singleton(UserMongoRepository),
        _user_security_service=SecurityAppContainer.user_security_service,
        _client1C=_client1C,
        _client_corportal=_client_corportal,
    )
