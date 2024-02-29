from dependency_injector import containers, providers
from core.api.apps.comm.service_v1 import CommService
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.client_1c.containers import Client1cContainer


class CommContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Comm"""

    wiring_config = containers.WiringConfiguration(modules=[
        ".routes",
        "core.admin_panel.registration",
        "core.api.apps.comm.routes"
    ])

    _client1c_container = providers.Container(
        Client1cContainer
    )

    comm_service = providers.Factory(
        CommService,
        _client1C=providers.Singleton(Client1cContainer.service),
        _user_repository=providers.Singleton(UserMongoRepository),
    )
