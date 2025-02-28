import aioredis
from dependency_injector import containers, providers

from core.srv.cache.redis import get_redis_pool_from_storage
from core.srv.config import RedisDatabases


class RedisCache:
    redis: aioredis.Redis

    def __init__(self, redis):
        self.redis = redis


class CacheCoreContainer(containers.DeclarativeContainer):

    client = providers.AbstractSingleton()


class RedisCacheCoreContainer(CacheCoreContainer):
    """
    Контейнер для взаимодействия с Redis
    """

    db = providers.Object(RedisDatabases.DEFAULT)

    pool = providers.Resource(get_redis_pool_from_storage, db=db)

    client = providers.Singleton(aioredis.StrictRedis, connection_pool=pool)
