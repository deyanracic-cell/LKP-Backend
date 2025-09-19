import hashlib
import ipaddress
from datetime import timedelta
from typing import List, Optional

import aioredis
from aioredis import StrictRedis
from loguru import logger

from core.srv.cache.redis import RedisConnectionPoolStorage

# ToDo Реализовать контейнер с параметрами для инициализации сервиса. Импорт локальных подсетей убрать.
from core.srv.config import LOCAL_SUBNETS, SMS_SECRET_KEY, WHITE_SUBNETS


class DdosProtectorCache:
    _redis_key = "security:ddos_protector"
    _expires = timedelta(seconds=55)
    _cumulative_expires = timedelta(seconds=300)
    _cumulative_expires_by_phone = timedelta(seconds=3600)
    _ban_expires = timedelta(hours=4)
    _salt_expires = timedelta(weeks=100)

    def __init__(self):
        self.redis = StrictRedis(connection_pool=RedisConnectionPoolStorage.get_connection_pool())

    def _get_phone_key(self, phone: str) -> str:
        return ":".join((self._redis_key, phone))

    def _get_cumulative_key(self, client: str) -> str:
        return ":".join((self._redis_key, "cumulative", client))

    def __get_ban_key(self, client: str) -> str:
        return ":".join((self._redis_key, "ban", client))

    def _get_salt_key(self, salt: str) -> str:
        return ":".join((self._redis_key, "salt", salt))

    async def _get_value(self, key: str) -> Optional[str]:
        try:
            value = await self.redis.get(key)
        except aioredis.exceptions.ConnectionError:
            logger.error("Проблема при подключении к Redis")
            return
        except Exception:
            logger.opt(exception=True).error("Не удалось получить данные ddos protector из кэша")
            return

        if value is None:
            return

        return value

    async def get_value(self, phone: str) -> Optional[str]:
        key = self._get_phone_key(phone)
        return await self._get_value(key)

    async def get_cumulative_value(self, client: str):
        key = self._get_cumulative_key(client)
        value = await self._get_value(key)
        return int(value) if value else 0

    async def get_ban_value(self, client: str) -> Optional[str]:
        key = self.__get_ban_key(client)
        return await self._get_value(key)

    async def get_salt_value(self, salt: str) -> Optional[str]:
        key = self._get_salt_key(salt)
        return await self._get_value(key)

    async def _set_value(self, key: str, expires, value: int = 1) -> None:
        try:
            await self.redis.setex(key, expires, value)
        except aioredis.exceptions.ConnectionError:
            logger.error("Проблема при подключении к Redis")
            return
        except Exception:
            logger.opt(exception=True).error("Не удалось инкриминировать значение ddos protector в кэше")
            return

    async def set_value(self, phone: str) -> None:
        key = self._get_phone_key(phone)
        await self._set_value(key, self._cumulative_expires_by_phone, 1)

    async def set_cumulative_value(self, client: str, value: int) -> None:
        key = self._get_cumulative_key(client)
        await self._set_value(key, self._cumulative_expires, value)

    async def set_ban_value(self, client: str) -> None:
        key = self.__get_ban_key(client=client)
        await self._set_value(key, self._ban_expires, 1)

    async def set_salt_value(self, salt: str) -> None:
        key = self._get_salt_key(salt)
        await self._set_value(key, self._salt_expires, 1)


# TODO: DEPRECATED - DdosProtectorService не используется в проекте и может быть удален.
class DdosProtectorService:
    # ToDo На данный момент этот сервис был быстро сделан для /auth/sms и он работает.
    #  Если его использовать и для других роутов, то все поламается, т.к. не учитывается URL

    _max_cumulative_ip_value = 20
    _max_cumulative_phone_value = 3
    _local_subnets: List[str]
    _white_subnets: List[str]
    _sms_secret_key: str

    def __init__(self, local_subnets: List, white_subnets: List[str], sms_secret_key: str):
        self.cache = DdosProtectorCache()
        self._local_subnets = local_subnets
        self._white_subnets = white_subnets
        self._sms_secret_key = sms_secret_key

    async def _has_flag_value_in_cache(self, phone: str) -> bool:
        value = await self.cache.get_value(phone=phone)
        return value is not None

    async def _has_salt_in_cache(self, salt: str) -> bool:
        value = await self.cache.get_salt_value(salt=salt)
        return value is not None

    async def _has_flag_ban_in_cache(self, client: str) -> bool:
        value = await self.cache.get_ban_value(client=client)
        return value is not None

    async def _cumulative_value_in_cache(self, client: str) -> int:
        return await self.cache.get_cumulative_value(client=client)

    async def _set_ban_value_in_cache(self, client: str):
        return await self.cache.set_ban_value(client=client)

    async def _set_salt_in_cache(self, salt: str):
        return await self.cache.set_salt_value(salt=salt)

    @staticmethod
    def _ip_in_subnets(client_ip: str, subnets: [str]) -> bool:
        result = False
        for subnet in subnets:
            ipv_network = ipaddress.ip_network(subnet, strict=False)
            result = result or ipaddress.IPv4Address(client_ip) in ipv_network

        return result

    def _ip_in_local_subnets(self, client_ip: str) -> bool:
        return self._ip_in_subnets(client_ip=client_ip, subnets=self._local_subnets)

    def _ip_in_white_subnets(self, client_ip: str) -> bool:
        return self._ip_in_subnets(client_ip=client_ip, subnets=self._local_subnets + self._white_subnets)

    async def _cumulative_value_exceeds_maximum(self, client: str, max: int) -> bool:
        if await self._has_flag_ban_in_cache(client=client):
            return True

        cumulative_value = await self._cumulative_value_in_cache(client=client) + 1

        if cumulative_value > max:
            await self._set_ban_value_in_cache(client=client)
            await self.cache.set_cumulative_value(client=client, value=0)
            return True
        else:
            await self.cache.set_cumulative_value(client=client, value=cumulative_value)

        return False

    async def has_access_by_phone(self, phone: str, client_ip: str) -> bool:
        if self._ip_in_local_subnets(client_ip=client_ip):
            return True

        if await self._cumulative_value_exceeds_maximum(client=phone, max=self._max_cumulative_phone_value):
            return False

        # has_access = False
        #
        # has_flag = await self._has_flag_value_in_cache(phone=phone)
        # if not has_flag:
        #     await self.cache.set_value(phone=phone)
        #     has_access = True

        return True

    async def has_access_by_ip(self, client_ip: str) -> bool:
        if self._ip_in_white_subnets(client_ip=client_ip):
            return True

        return not await self._cumulative_value_exceeds_maximum(client=client_ip, max=self._max_cumulative_ip_value)

    async def has_access_by_key(self, phone: str, client_ip: str, sign: str, salt: str) -> bool:
        if self._ip_in_local_subnets(client_ip=client_ip):
            return True

        if sign is None or salt is None:
            return False

        if await self._has_salt_in_cache(salt=salt):
            return False
        await self._set_salt_in_cache(salt=salt)

        first = hashlib.md5(self._sms_secret_key.encode()).hexdigest()
        second = hashlib.sha256(salt.encode()).hexdigest()
        third = hashlib.sha1(phone.encode()).hexdigest()
        fourth = hashlib.md5(first.encode() + second.encode()).hexdigest()
        fifth = hashlib.sha256(fourth.encode() + third.encode()).hexdigest()
        _sign = hashlib.sha224(fifth.encode()).hexdigest()

        return _sign == sign


# TODO: DEPRECATED - Этот экземпляр не используется в проекте и может быть удален
ddos_protector_service = DdosProtectorService(LOCAL_SUBNETS, WHITE_SUBNETS, SMS_SECRET_KEY)
