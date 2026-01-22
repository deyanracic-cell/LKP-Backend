import abc
import datetime
import json
from typing import Union

import aioredis
from passlib.context import CryptContext
from pydantic import parse_obj_as
from pydantic.json import pydantic_encoder

from core.srv.config import FAILED_LOGINS_COUNT
from core.srv.security import security
from core.srv.security.models import FailedLogin, FailedLoginsList
from core.srv.services.security.exceptions.login import SecurityExceedingLimitLoginException


class AbstractLogin(abc.ABC):
    redis: aioredis.Redis
    expires_in: int

    @abc.abstractmethod
    async def verify_password(
        self,
        client: str,
        login: str,
        plain_password: Union[str, bytes],
        hashed_password: Union[str, bytes],
    ):
        """Метод для сверки переданного пароля и хеша с ограничением количества неуспешных попыток входа"""


class LoginService(AbstractLogin):
    _key = "security:failed_logins"

    def __init__(self, cache_container, expires_in: int):
        self.redis = cache_container.redis
        self.expires_in = expires_in
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def __client_key(self, client: str, login: str):
        return f"{self._key}_{client}_{login}"

    async def __get_failed_logins(self, client: str, login: str) -> FailedLoginsList or None:
        failed_logins_raw = await self.redis.get(self.__client_key(client, login))
        if not failed_logins_raw:
            return None
        failed_logins_data = json.loads(failed_logins_raw)

        return parse_obj_as(FailedLoginsList, failed_logins_data) if failed_logins_raw else None

    async def __set_failed_login(self, client: str, login: str, failed_logins: FailedLoginsList):
        try:
            _failed_logins = failed_logins if failed_logins else FailedLoginsList(login=[])
            if not _failed_logins.login:
                _failed_logins.login = []
            _failed_logins.login.append(FailedLogin(time=datetime.datetime.now()))

            data = json.dumps(_failed_logins, default=pydantic_encoder)
            await self.redis.setex(self.__client_key(client, login), self.expires_in, data)
        except aioredis.exceptions.ConnectionError as e:
            print(f"Ошибка при подключении к Redis при записи доступов: {e}")
            # TODO Тут необходимо записать ошибку в лог
            return
        except Exception as e:
            print(f"Ошибка при записи доступов в Redis: {e}")
            # TODO Тут необходимо записать ошибку в лог
            return

    async def __clear_failed_login(self, client: str, login: str):
        try:
            await self.redis.delete(self.__client_key(client, login))
        except aioredis.exceptions.ConnectionError as e:
            print(f"Ошибка при подключении к Redis при записи доступов: {e}")
            # TODO Тут необходимо записать ошибку в лог
            return
        except Exception as e:
            print(f"Ошибка при записи доступов в Redis: {e}")
            # TODO Тут необходимо записать ошибку в лог
            return

    async def clear_failed_logins_by_login(self, login: str) -> int:
        """Очистить все записи о неудачных попытках входа для логина (все клиенты)"""
        deleted_count = 0
        try:
            pattern = f"{self._key}_*_{login}"
            cursor = 0
            while True:
                cursor, keys = await self.redis.scan(cursor, match=pattern, count=100)
                if keys:
                    deleted_count += await self.redis.delete(*keys)
                if cursor == 0:
                    break
            return deleted_count
        except aioredis.exceptions.ConnectionError as e:
            print(f"Ошибка при подключении к Redis при очистке failed logins: {e}")
            return deleted_count
        except Exception as e:
            print(f"Ошибка при очистке failed logins из Redis: {e}")
            return deleted_count

    @staticmethod
    def __verify_password(plain_password, hashed_password) -> bool:
        """
        Сравнение введенного пароля с хэшем
        """
        return security.verify_password(plain_password, hashed_password)

    async def verify_password(self, client, login, plain_password, hashed_password):
        try:
            failed_logins = await self.__get_failed_logins(client, login)
        except aioredis.exceptions.ConnectionError as e:
            print(f"Ошибка при подключении к Redis при получении неуспешных попыток входа в админ-панель: {e}")
            # TODO Тут необходимо записать ошибку в лог
            return
        except Exception as e:
            print(f"Ошибка при получении количества неуспешных попыток входа из Redis: {e}")
            # TODO Тут необходимо записать ошибку в лог
            return

        if failed_logins and len(failed_logins.login) >= FAILED_LOGINS_COUNT:
            print(
                f"Превышен лимит ошибочных попыток входа. "
                f"client: {client}, login: {login}, time: {datetime.datetime.now()}"
            )
            # TODO Тут необходимо записать ошибку в лог
            raise SecurityExceedingLimitLoginException

        # if self.pwd_context.verify(plain_password, hashed_password):
        if self.__verify_password(plain_password, hashed_password):
            await self.__clear_failed_login(client, login)
            return True
        else:
            await self.__set_failed_login(client, login, failed_logins)
