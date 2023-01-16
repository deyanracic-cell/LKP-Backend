import dataclasses

from loguru import logger
from starlette.requests import Request

from core.api.apps.auth.models import User
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.func.url import get_endpoint_by_request
from core.srv.security.security import verify_password
from core.srv.services.core.services import BaseServiceNoLogging
from core.srv.services.loggers import services_pipeline_logger
from core.srv.services.security.exceptions import BaseSecurityException
from core.srv.services.security.exceptions.user_security import NoUserDataInPayloadException, \
    WrongUserDataInPayloadException, WrongUserLoginException, UserPasswordVerificationException
from core.srv.services.security.schemas.token import SecurityTokenData
from core.srv.services.security.services.permissions.services.permissions import UserPermissionsService
from core.srv.services.security.services.security import SecurityService


@dataclasses.dataclass
class UserSecurityService(BaseServiceNoLogging):
    """
    Сервис безопасности для пользователя
    """

    _user_repository: UserMongoRepository

    _user_permissions_service: UserPermissionsService
    _security_service: SecurityService

    _user_field = "username"

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def has_access(self, user: User, endpoint: str, method: str) -> bool:
        """
        Имеет ли пользовать доступ по endpoint'у с данным методом

        :param user: пользователь
        :param endpoint: url запроса
        :param method: метод запроса
        :return: bool
        """
        has_access = await self._user_permissions_service.user_has_access(user=user,
                                                                          endpoint=endpoint,
                                                                          method=method)
        return has_access

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def has_access_by_request(self, user: User, request: Request) -> bool:
        """
        Имеет ли пользовать доступ по данному HTTP запросу

        :param user: пользователь
        :param request: HTTP запрос
        :return: bool
        """
        has_access = await self._user_permissions_service.user_has_access(user=user,
                                                                          endpoint=get_endpoint_by_request(request),
                                                                          method=request.method)
        return has_access

    def _get_payload_data_by_user(self, user: User) -> dict:
        data = {
            self._user_field: user.login
        }
        return data

    def _get_user_login_from_payload(self, payload: dict) -> str:
        return payload.get(self._user_field)

    def _create_token_data_by_user(self, user: User) -> SecurityTokenData:
        data = self._get_payload_data_by_user(user=user)

        token_data = self._security_service.create_token_data(data)

        return token_data

    async def _get_user_by_token_payload(self, payload: dict) -> User:
        """
        :param payload: payload токена
        :return: пользователь
        :raises NoUserDataInPayloadException: если нет данных о пользователе в payload токена
        :raises WrongUserDataInPayloadException: если не удалось получить пользователя по данным из payload токена
        """
        user_login = self._get_user_login_from_payload(payload)
        if user_login is None:
            msg_err = "Нет данных о пользователе в payload токена"
            self.app_logger.logger.error(msg_err)
            raise NoUserDataInPayloadException(msg_err)

        user = await self._user_repository.get_user_by_login(user_login)
        if user is None:
            msg_err = "Не удалось получить пользователя по данным из payload токена"
            with self.app_logger.contextualize(dict(user_login=user_login)) as cl:
                cl.logger.error(msg_err)
            raise WrongUserDataInPayloadException(msg_err)

        return user

    async def _get_user_by_token(self, token: str) -> User:
        """
        :raises BaseSecurityException: если произошла ошибка при декодировании токена (см. SecurityService.verify_token)
        :raises NoUserDataInPayloadException: если нет данных о пользователе в payload токена
        :raises WrongUserDataInPayloadException: если не удалось получить пользователя по данным из payload токена
        """
        payload = self._security_service.verify_token(token)

        user = await self._get_user_by_token_payload(payload=payload)

        return user

    async def _get_user_by_access_token(self, access_token: str) -> User:
        """
        :raises BaseSecurityException: если произошла ошибка при декодировании
            access токена (см. SecurityService.verify_access_token)
        :raises NoUserDataInPayloadException: если нет данных о пользователе в payload токена
        :raises WrongUserDataInPayloadException: если не удалось получить пользователя по данным из payload токена
        """
        payload = self._security_service.verify_access_token(access_token)

        user = await self._get_user_by_token_payload(payload=payload)

        return user

    async def _get_user_by_refresh_token(self, refresh_token: str) -> User:
        """
        :raises BaseSecurityException: если произошла ошибка при декодировании
            refresh токена (см. SecurityService.verify_refresh_token)
        :raises NoUserDataInPayloadException: если нет данных о пользователе в payload токена
        :raises WrongUserDataInPayloadException: если не удалось получить пользователя по данным из payload токена
        """
        payload = self._security_service.verify_refresh_token(refresh_token)

        user = await self._get_user_by_token_payload(payload=payload)

        return user

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_user_by_token(self, token: str) -> User:
        """
        Получить пользователя по токену (access или refresh токену)

        :param token: access или refresh токен
        :return: пользователь
        :raises BaseSecurityException: если произошла ошибка при декодировании
            refresh токена (см. SecurityService.verify_token)
        :raises NoUserDataInPayloadException: если нет данных о пользователе в payload токена
        :raises WrongUserDataInPayloadException: если не удалось получить пользователя по данным из payload токена
        """
        user = await self._get_user_by_token(token)
        return user

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_user_by_access_token(self, access_token: str) -> User:
        """
        Получить пользователя по access токену

        :param access_token: access токен
        :return: пользователь
        :raises BaseSecurityException: если произошла ошибка при декодировании
            access токена (см. SecurityService.verify_access_token)
        :raises NoUserDataInPayloadException: если нет данных о пользователе в payload токена
        :raises WrongUserDataInPayloadException: если не удалось получить пользователя по данным из payload токена
        """
        user = await self._get_user_by_access_token(access_token)
        return user

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_user_by_refresh_token(self, refresh_token: str) -> User:
        """
        Получить пользователя по refresh токену

        :param refresh_token: refresh токен
        :return: пользователь
        :raises BaseSecurityException: если произошла ошибка при декодировании
            refresh токена (см. SecurityService.verify_refresh_token)
        :raises NoUserDataInPayloadException: если нет данных о пользователе в payload токена
        :raises WrongUserDataInPayloadException: если не удалось получить пользователя по данным из payload токена
        """
        user = await self._get_user_by_refresh_token(refresh_token)
        return user

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def create_token_data_by_user(self, user: User) -> SecurityTokenData:
        """
        Создать токены для пользователя

        :param user: пользователь
        :return: данные токенов доступа
        """
        token_data = self._create_token_data_by_user(user=user)

        with self.app_logger.contextualize(dict(user_login=user.login)) as cl:
            cl.logger.debug("Созданы токены для пользователя")

        return token_data

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def create_token_data_by_refresh_token(self, refresh_token: str) -> SecurityTokenData:
        """
        Создать токены по refresh токену (обновить токен)

        :param refresh_token: refresh токен
        :return: данные токенов доступа
        :raises BaseSecurityException: если произошла ошибка при декодировании
            refresh токена (см. SecurityService.verify_token)
        :raises NoUserDataInPayloadException: если нет данных о пользователе в payload токена
        :raises WrongUserDataInPayloadException: если не удалось получить пользователя из БД по данным из payload токена
        """

        user = await self._get_user_by_refresh_token(refresh_token=refresh_token)

        token_data = self._create_token_data_by_user(user=user)

        with self.app_logger.contextualize(dict(user_login=user.login)) as cl:
            cl.logger.debug("Созданы токены для пользователя на основе refresh токена")

        return token_data

    async def _get_user_by_login(self, user_login: str) -> User:
        """
        :raises WrongUserLoginException: если не удалось получить пользователя по логину
        """
        user = await self._user_repository.get_user_by_login(login=user_login)
        if user is None:
            msg_err = "Не удалось получить пользователя по логину"
            with self.app_logger.contextualize(dict(user_login=user_login)) as cl:
                cl.logger.error(msg_err)
            raise WrongUserLoginException(msg_err)

        return user

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_user_by_login_and_password(self, user_login: str, user_password: str) -> User:
        """
        Получить пользователя по логину

        :param user_login: уникальный логин пользователя
        :param user_password: пароль пользователя
        :return: пользователь
        :raises WrongUserLoginException: если не удалось получить пользователя по логину
        :raises UserPasswordVerificationException: если пароль пользователя не прошел проверку на валидность
        """
        user = await self._get_user_by_login(user_login=user_login)

        if not verify_password(user_password, user.hashed_password):
            msg_err = "Пароль пользователя не прошел проверку на валидность"
            with self.app_logger.contextualize(dict(user_login=user_login)) as cl:
                cl.logger.error(msg_err)
            raise UserPasswordVerificationException(msg_err)

        return user
