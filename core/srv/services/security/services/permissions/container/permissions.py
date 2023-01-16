import aioredis as aioredis
from dependency_injector import containers, providers

from core.srv.config import PERMISSIONS_EXPIRES_IN
from core.srv.services.security.services.permissions.cache import PermissionsRedisCache
from core.srv.services.security.services.permissions.container.caches import RedisCacheCoreContainer


class SecurityRedisCache:
    redis: aioredis.Redis

    def __init__(self, redis):
        self.redis = redis


class PermissionsContainer(containers.DeclarativeContainer):
    """Контейнер получения/записи разрешений"""

    _cache = providers.Container(
        RedisCacheCoreContainer
    )

    service = providers.Factory(
        PermissionsRedisCache,
        cache=providers.Singleton(
            SecurityRedisCache,
            redis=_cache.client
        ),
        expires_in=PERMISSIONS_EXPIRES_IN
    )
