from dependency_injector import containers, providers
from core.srv.apps.auth.service_v1 import AuthService
from core.srv.services.client_1c.containers import Client1cContainer


class AuthContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Auth"""

    wiring_config = containers.WiringConfiguration(modules=[".routes"])

    _client1c_container = providers.Container(
        Client1cContainer
    )

    auth_service = providers.Factory(
        AuthService,
        client1c_container=_client1c_container
    )