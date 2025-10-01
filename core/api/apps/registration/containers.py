from dependency_injector import containers, providers

from core.api.apps.registration.service_v1 import RegistrationService
from core.srv.db.repositories.wares_group import WaresGroupMongoRepository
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
            # "core.srv.security.dependencies",
            # "core.srv.login_redirect",
            # "core.srv.func.func",
        ]
    )

    _core = providers.Container(ServiceCoreContainer, app_name=providers.Object("Security"))

    _external_services = providers.Container(ExternalServicesContainer)

    wares_group_repository = providers.Factory(WaresGroupMongoRepository)

    registration_service = providers.Factory(
        RegistrationService,
        client1c_service=_external_services.client1c_service,
        corportal_service=_external_services.corportal_service,
        dadata_service=_external_services.dadata_service,
        idoc_service=_external_services.idoc_service,
        wares_group_repository=wares_group_repository,
    )

    # HTTP‑клиенты на основе наследования
    corportal_http_client = providers.Factory(CorPortalHttpClient)
    dadata_http_client = providers.Factory(DaDataHttpClient)
    idoc_http_client = providers.Factory(IdocHttpClient)
    client1c_http_client = providers.Factory(Client1cHttpClient)
