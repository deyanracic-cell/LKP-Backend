from dependency_injector import containers, providers
from core.api.apps.auth.service_v1 import AuthService
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.client_1c.containers import Client1cContainer
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.security.services.security import SecurityService


class AuthContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Auth"""

    wiring_config = containers.WiringConfiguration(modules=[
        ".routes",
        "core.srv.security.dependencies",
        "core.srv.login_redirect",
        "core.srv.func.func",
    ])

    _core = providers.Container(
        ServiceCoreContainer,
        app_name=providers.Object("Security")
    )

    _client1c_container = providers.Container(
        Client1cContainer
    )

    security_service = providers.Factory(
        SecurityService,
        app_logger=_core.app_logger,
    )

    auth_service = providers.Factory(
        AuthService,
        _user_repository=providers.Factory(UserMongoRepository),
        _security_service=security_service,
        client1c_container=_client1c_container
    )