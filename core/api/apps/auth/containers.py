from dependency_injector import containers, providers

from core.api.apps.auth.service_v1 import AuthService
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.client_1c.containers import Client1cContainer
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.external_services_container import ExternalServicesContainer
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
    _external_services = providers.Container(ExternalServicesContainer)

    auth_service = providers.Factory(
        AuthService,
        _user_repository=providers.Singleton(UserMongoRepository),
        _user_security_service=SecurityAppContainer.user_security_service,
        _client1c_service=_client1c_container.service,
        _sms_service=_external_services.sms_service,
        _corportal_service=_external_services.corportal_service,
    )
