import aioredis

from core.srv.config import REDIS_HOST, REDIS_PORT, RedisDatabases


def init_redis_pool(db: RedisDatabases = RedisDatabases.DEFAULT, decode_responses: bool = True):
    pool = aioredis.ConnectionPool(host=REDIS_HOST, port=REDIS_PORT, db=db.value, decode_responses=decode_responses)
    yield pool
    pool.disconnect()
