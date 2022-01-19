from dependency_injector import containers, providers

from core.srv.security.container.permission_creator import PermissionCreatorContainer
from core.srv.security.container.permissions import PermissionsContainer
from core.srv.security.services.security import SecurityService


class SecurityContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Security"""

    service = providers.Factory(
        SecurityService,
        cache_container=providers.Singleton(
            PermissionsContainer
        ),
        permission_creator_container=providers.Singleton(
            PermissionCreatorContainer
        )
    )
