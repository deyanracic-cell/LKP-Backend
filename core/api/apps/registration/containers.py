from dependency_injector import containers, providers

from core.api.apps.comm.service_v1 import CommService
from core.api.apps.registration.service_v1 import RegistrationService
from core.api.apps.registration.service_v2_inheritance import RegistrationServiceInheritance
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.client_1c.containers import Client1cContainer
from core.srv.services.core.containers.core import ServiceCoreContainer
from core.srv.services.external_services_container import ExternalServicesContainer
from core.srv.services.inheritance_clients import (
    Client1cHttpClient,
    CorPortalHttpClient,
    DaDataHttpClient,
    IdocHttpClient,
)


class RegistrationContainer(containers.DeclarativeContainer):
    """Главный контейнер приложения регистрации"""

    wiring_config = containers.WiringConfiguration(
        modules=[
            ".routes",
            ".routes_inheritance",
            # "core.srv.security.dependencies",
            # "core.srv.login_redirect",
            # "core.srv.func.func",
        ]
    )

    _core = providers.Container(ServiceCoreContainer, app_name=providers.Object("Security"))

    _client1c_container = providers.Container(Client1cContainer)

    _external_services = providers.Container(ExternalServicesContainer)

    common_service = providers.Factory(
        CommService,
        _client1C=Client1cContainer.service,
        _user_repository=providers.Singleton(UserMongoRepository),
    )

    registration_service = providers.Factory(
        RegistrationService,
        client1c_service=_client1c_container.service,
        corportal_service=_external_services.corportal_service,
        dadata_service=_external_services.dadata_service,
        idoc_service=_external_services.idoc_service,
    )

    # HTTP‑клиенты на основе наследования
    corportal_http_client = providers.Factory(CorPortalHttpClient)
    dadata_http_client = providers.Factory(DaDataHttpClient)
    idoc_http_client = providers.Factory(IdocHttpClient)
    client1c_http_client = providers.Factory(Client1cHttpClient)

    # Альтернативный сервис регистрации (подход с наследованием)
    registration_service_inheritance = providers.Factory(
        RegistrationServiceInheritance,
        corportal_client=corportal_http_client,
        dadata_client=dadata_http_client,
        idoc_client=idoc_http_client,
        client1c_client=client1c_http_client,
    )
