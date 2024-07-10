import abc
import dataclasses
import json
import aioredis

from typing import Optional
from pydantic import parse_obj_as, TypeAdapter
from pydantic.json import pydantic_encoder

from core.srv.security.models import PermissionModel


@dataclasses.dataclass
class RedisCache:
    redis: aioredis.Redis


class AbstractPermissionsCache(abc.ABC):
    """Абстрактный класс кэша для работы с ролями и разрешениями"""
    expires_in: int

    @abc.abstractmethod
    async def get_permissions(self) -> PermissionModel:
        pass

    @abc.abstractmethod
    async def set_permissions(self, permissions: PermissionModel):
        pass


class PermissionsRedisCache(AbstractPermissionsCache,
                            RedisCache):
    """Класс redis кэша для работы с ролями и разрешениями"""

    _key = "security:permissions"

    def __init__(self, cache, expires_in: int):
        self.cache = cache
        self.expires_in = expires_in

    async def get_permissions(self) -> Optional[PermissionModel]:
        """
        Получить роли и их разрешения из кэша

        :return: роли
        :raises ProcessingCacheExpired: если данные кэша просрочены
        """

        try:
            permissions_raw = await self.cache.redis.get(self._key)
        except aioredis.exceptions.ConnectionError as e:
            print(f'Ошибка при подключении к Redis при получении доступов: {e}')
            # TODO Тут необходимо записать ошибку в лог
            return None
        except Exception as e:
            print(f'Ошибка при получении доступов из Redis: {e}')
            # TODO Тут необходимо записать ошибку в лог
            return None

        if permissions_raw is None:
            return None

        permissions_data = json.loads(permissions_raw)

        if not permissions_data:
            return None

        return TypeAdapter(PermissionModel).validate_python(permissions_data)

    async def set_permissions(self, permissions: PermissionModel):
        """Сохранить роли и их разрешения в кэш"""
        try:
            data = json.dumps(permissions, default=pydantic_encoder)
            await self.cache.redis.setex(self._key, self.expires_in, data)
        except aioredis.exceptions.ConnectionError as e:
            print(f'Ошибка при подключении к Redis при записи доступов: {e}')
            # TODO Тут необходимо записать ошибку в лог
            return
        except Exception as e:
            print(f'Ошибка при записи доступов в Redis: {e}')
            # TODO Тут необходимо записать ошибку в лог
            return
