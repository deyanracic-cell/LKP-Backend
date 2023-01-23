from dependency_injector import containers, providers
from core.srv.services.security.services.permissions.services.permission_creator import PermissionCreatorService


class PermissionCreatorContainer(containers.DeclarativeContainer):
    """Контейнер для класса создания модели доступа для помещения в кэш"""

    service = providers.Factory(
        PermissionCreatorService
    )
