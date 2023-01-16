import dataclasses
from typing import Union, Optional

from bson import ObjectId
from loguru import logger
from starlette.requests import Request

from core.api.apps.auth.models import User
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.core.services import BaseService
from core.srv.services.loggers import services_pipeline_logger
from core.srv.services.security.exceptions import BaseSecurityException
from core.srv.services.security.services.security import SecurityService
from core.srv.services.security.services.user_security import UserSecurityService
from core.srv.services.users.exceptions import UserNotFoundException, BaseUserException


@dataclasses.dataclass
class UserService(BaseService):
    """
    Сервис для работы с пользователем (участником программы лояльности)
    """
    _user_repository: UserMongoRepository

    _security_service: SecurityService
    _user_security_service: UserSecurityService

    async def _get_user_by_full_token(self, full_token: str) -> User:
        auth_schema, token = self._security_service.get_parsed_full_token(full_token=full_token)

        self._security_service.verify_auth_schema(auth_schema=auth_schema)

        self._security_service.verify_access_token(access_token=token)

        try:
            user = await self._user_security_service.get_user_by_token(token=token)
        except Exception as e:
            msg_err = "Не удалось найти пользователя по токену"
            self.app_logger.logger.error(msg_err)
            raise UserNotFoundException(msg_err) from e

        return user

    @logger.catch(exclude=(BaseUserException, BaseSecurityException), reraise=True,
                  onerror=services_pipeline_logger.service.onerror)
    async def get_user_by_full_token(self, full_token: str) -> User:
        """
        Получить пользователя по полному access токену (схема + токен)

        :param full_token: токен доступа (со схемой)
        :return: пользователь
        :raises UnsupportedAuthSchemaException: если передан токен с неподдерживаемой схемой аутентификации
        :raises TokenDecodeException: если произошла ошибка декодирования токена
        :raises UserNotFoundException: если не найден пользователь по payload из токена
        """
        user = await self._get_user_by_full_token(full_token=full_token)

        return user

    @logger.catch(exclude=(BaseUserException, BaseSecurityException), reraise=True,
                  onerror=services_pipeline_logger.service.onerror)
    async def get_user_by_request(self, request: Request) -> User:
        """
        Получить пользователя по HTTP запросу (с проверкой токена)

        :param request: HTTP запрос
        :return: пользователь
        :raises RequestWithoutAuthHeaderException: если в HTTP запросе нет заголовка авторизации
        :raises UserUnsupportedAuthSchemaException: если передан токен с неподдерживаемой схемой авторизации
        :raises UserTokenDecodeException: если произошла ошибка декодирования токена
        :raises UserNotFoundException: если не найден пользователь по payload из токена
        """
        full_token = self._security_service.get_full_token_by_request_headers(request=request)

        user = await self._get_user_by_full_token(full_token=full_token)

        return user

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_user_by_id(self, user_id: Union[str, ObjectId]) -> Optional[User]:
        """
        Получить пользователя по идентификатору

        :param user_id: идентификатор пользователя
        :return: пользователь
        """
        user = await self._user_repository.get_user_by_id(user_id)
        return user

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def is_processing_user(self, user: User) -> bool:
        """Зарегистрирован ли пользователь в процессинге"""
        return bool(user.processing_id)

    @logger.catch(exclude=BaseUserException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def is_user_register_completed(self, user: User) -> bool:
        """Прошел ли пользователь полную регистрацию"""
        return bool(user.client_registered)
