import aioredis
from dependency_injector import providers, containers

from core.srv.cache.redis import init_redis_pool
from core.srv.config import RedisDatabases


class CacheCoreContainer(containers.DeclarativeContainer):

    client = providers.AbstractSingleton()


class RedisCacheCoreContainer(CacheCoreContainer):
    """
    Контейнер для взаимодействия с Redis
    """

    db = providers.Object(RedisDatabases.DEFAULT)

    pool = providers.Resource(
        init_redis_pool,
        db=db
    )

    client = providers.Singleton(
        aioredis.StrictRedis,
        connection_pool=pool
    )
