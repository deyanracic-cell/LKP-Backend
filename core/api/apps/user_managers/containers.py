from dependency_injector import containers, providers

from core.api.apps.user_managers.service_v1 import UserManagersService
from core.srv.services.client_1c.containers import Client1cContainer


class UserManagersContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения UserManagers"""

    wiring_config = containers.WiringConfiguration(modules=[".routes",
                                                            "core.api.apps.registration.routes", ])

    _client1c_container = providers.Container(
        Client1cContainer
    )

    user_managers_service = providers.Factory(
        UserManagersService,
        client1c_container=_client1c_container
    )
