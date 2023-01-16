from dependency_injector import containers, providers

from core.srv.config import FAILED_LOGINS_EXPIRES_IN
from core.srv.services.security.services.login import LoginService
from core.srv.services.security.services.permissions.container.caches import RedisCacheCoreContainer
from core.srv.services.security.services.permissions.container.permission_creator import PermissionCreatorContainer
from core.srv.services.security.services.permissions.container.permissions import PermissionsContainer, \
    SecurityRedisCache
from core.srv.services.security.services.permissions.services.permissions import UserPermissionsService
from core.srv.services.security.services.security import SecurityService


class SecurityContainer(containers.DeclarativeContainer):
    """Основной контейнер приложения Security"""

    _cache = providers.Container(
        RedisCacheCoreContainer
    )

    permissions_service = providers.Factory(
        SecurityService,
        cache_container=providers.Singleton(
            PermissionsContainer
        ),
        permission_creator_container=providers.Singleton(
            PermissionCreatorContainer
        )
    )

    login_service = providers.Factory(
        LoginService,
        cache_container=providers.Singleton(
            SecurityRedisCache,
            redis=_cache.client
        ),
        expires_in=FAILED_LOGINS_EXPIRES_IN
    )

    service = providers.Factory(
        UserPermissionsService,
        cache=PermissionsContainer.service,
        permission_creator=PermissionCreatorContainer.service
    )
