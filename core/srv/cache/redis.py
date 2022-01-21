from typing import Dict

import aioredis

from core.srv.config import REDIS_HOST, REDIS_PORT, RedisDatabases


def init_redis_pool(db: RedisDatabases = RedisDatabases.DEFAULT, decode_responses: bool = True):
    """
    Функция для создания пола соединений Redis с закрытием

    P.S.:
    Использовать ее правильно с ходу не получилось. А грандиозные архитектурные решения городить нет смысла
    Поэтому исп. RedisConnectionPoolStorage (через функцию get_redis_pool_from_storage если идет работа через контейнер)
    """
    pool = aioredis.ConnectionPool(host=REDIS_HOST, port=REDIS_PORT, db=db.value, decode_responses=decode_responses)
    yield pool
    pool.disconnect()


def get_redis_pool_from_storage(db: RedisDatabases = RedisDatabases.DEFAULT):
    """Функция для получения пула соединений из синглтон хранилища пулов"""
    yield RedisConnectionPoolStorage.get_connection_pool(db)


class RedisConnectionPoolStorage:
    """
    Синглтон хранилище пула соединений Redis
    """

    __pools: Dict[RedisDatabases, aioredis.ConnectionPool]

    def __new__(cls):
        cls.__pools = cls.__create_dict_of_pool_by_db()

    @classmethod
    def __create_dict_of_pool_by_db(cls):
        return dict([(db, cls.__create_redis_pool(db)) for db in RedisDatabases])

    @classmethod
    def __create_redis_pool(cls, db: RedisDatabases, decode_responses: bool = True):
        return aioredis.ConnectionPool(host=REDIS_HOST, port=REDIS_PORT, db=db.value, decode_responses=decode_responses)

    @classmethod
    def get_connection_pool(cls, db: RedisDatabases = RedisDatabases.DEFAULT):
        """Получить пул соединения Redis по db"""
        if not hasattr(cls, f"_{cls.__name__}__pools"):
            cls.__new__(cls)
        return cls.__pools[db]
