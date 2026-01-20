from dependency_injector import containers, providers

from core.api.apps.comm.service_v1 import CommService
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.external_services_container import ExternalServicesContainer


class CommContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Comm"""

    wiring_config = containers.WiringConfiguration(
        modules=[".routes", "core.admin_panel.registration", "core.api.apps.comm.routes"]
    )

    _external_services = providers.Container(ExternalServicesContainer)

    comm_service = providers.Factory(
        CommService,
        _client1c=_external_services.client1c_service,
        _user_repository=providers.Singleton(UserMongoRepository),
    )
