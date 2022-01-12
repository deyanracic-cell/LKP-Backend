import abc
import dataclasses
from typing import Optional

import aioredis

from core.srv.security.models import PermissionModel


@dataclasses.dataclass
class RedisCache:
    redis: aioredis.Redis


class AbstractPermissionsCache(abc.ABC):
    """Абстрактный класс кэша для работы с анкетой пользователя"""

    @abc.abstractmethod
    async def get_permissions(self) -> PermissionModel:
        pass

    @abc.abstractmethod
    async def set_permissions(self, permissions: PermissionModel):
        pass


class SecurityRedisCache(AbstractPermissionsCache,
                         RedisCache):
    """Класс redis кэша для работы с анкетой пользователя"""

    _key = "security:permissions"

    async def get_permissions(self) -> Optional[PermissionModel]:
        """
        Получить роли и их разрешения из кэша

        :return: роли
        :raises ProcessingCacheExpired: если данные кэша просрочены
        """

        try:
            questions = await self.redis.get(self._key)
        except aioredis.exceptions.ConnectionError:
            return
        except Exception as e:
            return

        return questions

    async def set_permissions(self, permissions: PermissionModel):
        """Сохранить роли и их разрешения в кэш"""

