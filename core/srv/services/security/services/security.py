import dataclasses
import re
from typing import Tuple, Dict, Any

import jwt
from loguru import logger
from starlette.requests import Request
from starlette.responses import Response

from core.srv.config import AUTH_SCHEMA, AUTH_HEADER_NAME
from core.srv.security.token import JWTUtils
from core.srv.services.core.services import BaseServiceNoLogging
from core.srv.services.loggers import services_pipeline_logger
from core.srv.services.security.exceptions import UnsupportedAuthSchemaException, BaseSecurityException, \
    NoAuthHeaderInRequestException, NoAuthCookieInRequestException, WrongFullTokenException, \
    TokenIsExpiredException, CriticalTokenSecurityException, NotExpectedTokenTypeException, NoTokenException
from core.srv.services.security.schemas.token import SecurityTokenData


@dataclasses.dataclass
class SecurityService(BaseServiceNoLogging):
    """
    Сервис безопасности
    """

    _full_token_pattern = r"^(?P<schema>\S+)\s{1}(?P<token>\S+)$"
    _full_token_pattern_re = re.compile(_full_token_pattern)

    _access_token_cookie_field = "token"
    _refresh_token_cookie_field = "refresh"

    def _verify_auth_schema(self, auth_schema: str) -> None:
        if auth_schema.lower() != AUTH_SCHEMA.lower():
            msg_err = f"Переданная схема аутентификации ({auth_schema}) - не поддерживается. " \
                      f"Поддерживаются след. схемы: {AUTH_SCHEMA}"
            self.app_logger.logger.error(msg_err)
            raise UnsupportedAuthSchemaException(msg_err)

    def _decode_token(self, token: str) -> Dict[str, Any]:
        try:
            print('_decode_token', token)
            payload = JWTUtils.decode_token(token)
        except jwt.ExpiredSignatureError as e:
            msg_err = "Время действия токена истекло"
            self.app_logger.logger.warning(msg_err)
            raise TokenIsExpiredException(msg_err) from e
        except Exception as e:
            msg_err = "Неверный токен"
            self.app_logger.logger.error(msg_err)
            raise CriticalTokenSecurityException(msg_err) from e

        return payload

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def get_parsed_full_token(self, full_token: str) -> Tuple[str, str]:
        """
        Распарсить полный токен (схема + токен)

        :param full_token: полный токен
        :return: схема, токен
        :raises NoTokenException: если нет токена
        :raises WrongFullTokenException: если не удалось распарсить полный токен
        """
        if full_token is None:
            raise NoTokenException

        match = self._full_token_pattern_re.match(full_token)
        if match is None:
            raise WrongFullTokenException

        auth_schema, token = match.group("schema", "token")

        return auth_schema, token

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def verify_auth_schema(self, auth_schema: str) -> None:
        """
        Проверить схему аутентификации

        :param auth_schema: схема
        :return:
        :raises UnsupportedAuthSchemaException: если переданная схема аутентификации не поддерживается
        """
        self._verify_auth_schema(auth_schema=auth_schema)

    @logger.catch(exclude=(BaseSecurityException, jwt.ExpiredSignatureError), reraise=True,
                  onerror=services_pipeline_logger.service.onerror)
    def verify_token(self, token: str) -> Dict[str, Any]:
        """
        Проверить токен

        :param token: токен
        :return: payload токена
        :raises TokenIsExpiredException: если истек срок действия токена
        :raises CriticalTokenSecurityException: если произошла ошибка при декодировании токена
        """
        payload = self._decode_token(token=token)
        return payload

    @logger.catch(exclude=(BaseSecurityException, jwt.ExpiredSignatureError), reraise=True,
                  onerror=services_pipeline_logger.service.onerror)
    def verify_access_token(self, access_token: str) -> Dict[str, Any]:
        """
        Проверить access токен

        :param access_token: access токен
        :return: payload токена
        :raises TokenIsExpiredException: если истек срок действия токена
        :raises NotExpectedTokenTypeException: если токен имеет не верный тип (т.е. не access)
        :raises CriticalTokenSecurityException: если произошла ошибка при декодировании токена
        """
        print('Процедура валидации токена', access_token)
        payload = self._decode_token(token=access_token)

        if not JWTUtils.is_access_token_by_payload(payload=payload):
            msg_err = "Данный токен не является access токеном"
            self.app_logger.logger.error(msg_err)
            raise NotExpectedTokenTypeException(msg_err)

        return payload

    @logger.catch(exclude=(BaseSecurityException, jwt.ExpiredSignatureError), reraise=True,
                  onerror=services_pipeline_logger.service.onerror)
    def verify_refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        """
        Проверить refresh токен

        :param refresh_token: refresh токен
        :return: payload токена
        :raises TokenIsExpiredException: если истек срок действия токена
        :raises NotExpectedTokenTypeException: если токен имеет не верный тип (т.е. не refresh)
        :raises CriticalTokenSecurityException: если произошла ошибка при декодировании токена
        """
        payload = self._decode_token(token=refresh_token)

        if not JWTUtils.is_refresh_token_by_payload(payload=payload):
            msg_err = "Данный токен не является refresh токеном"
            self.app_logger.logger.error(msg_err)
            raise NotExpectedTokenTypeException(msg_err)

        return payload

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def create_token_data(self, data: dict) -> SecurityTokenData:
        """
        Создать токены

        :param data: payload данные
        :return: данные токенов (токен доступа, refresh токен, время истечения токена доступа)
        """
        access_token, expires_in = JWTUtils.create_access_token(data)
        refresh_token, _ = JWTUtils.create_refresh_token(data)

        token_data = SecurityTokenData(access_token=access_token,
                                       refresh_token=refresh_token,
                                       expires_in=expires_in)

        return token_data

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def get_full_token_by_request_headers(self, request: Request) -> str:
        """
        Получить полный токен (схема + токен) из заголовков HTTP запроса

        :param request: HTTP запрос
        :return:
        :raises NoAuthHeaderInRequestException: если в HTTP запросе не найден заголовок аутентификации
        """
        full_token = request.headers.get(AUTH_HEADER_NAME)
        if full_token is None:
            msg_err = "В HTTP запросе не найден заголовок аутентификации"
            self.app_logger.logger.warning(msg_err)
            raise NoAuthHeaderInRequestException(msg_err)

        return full_token

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def get_access_token_by_request_cookies(self, request: Request) -> str:
        """
        Получить токен доступа (без схемы) из куков HTTP запроса

        :param request: HTTP запрос
        :return:
        :raises NoAuthCookieInRequestException: если в HTTP запросе не найден cookie аутентификации
        """

        access_token = request.cookies.get(self._access_token_cookie_field)
        if access_token is None:
            msg_err = "В HTTP запросе не найден cookie аутентификации"
            self.app_logger.logger.error(msg_err)
            raise NoAuthCookieInRequestException(msg_err)

        return access_token

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def get_refresh_token_by_request_cookies(self, request: Request) -> str:
        """
        Получить refresh токен из куков HTTP запроса

        :param request: HTTP запрос
        :return:
        :raises NoAuthCookieInRequestException: если в HTTP запросе не найден cookie аутентификации
        """

        refresh_token = request.cookies.get(self._refresh_token_cookie_field)
        if refresh_token is None:
            msg_err = "В HTTP запросе не найден cookie аутентификации"
            self.app_logger.logger.error(msg_err)
            raise NoAuthCookieInRequestException(msg_err)

        return refresh_token

    def _set_access_token_to_response_cookie(self, response: Response, access_token: str) -> None:
        response.set_cookie(key=self._access_token_cookie_field, value=access_token)

    def _set_refresh_token_to_response_cookie(self, response: Response, refresh_token: str) -> None:
        response.set_cookie(key=self._refresh_token_cookie_field, value=refresh_token)

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def set_access_token_to_response_cookie(self, response: Response, access_token: str) -> None:
        """
        Задать access токен в куки HTTP ответа

        :param response: HTTP ответ
        :param access_token: access токен
        :return:
        """
        self._set_access_token_to_response_cookie(response=response, access_token=access_token)

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def set_refresh_token_to_response_cookie(self, response: Response, refresh_token: str) -> None:
        """
        Задать refresh токен в куки HTTP ответа

        :param response: HTTP ответ
        :param refresh_token: refresh токен
        :return:
        """
        self._set_refresh_token_to_response_cookie(response=response, refresh_token=refresh_token)

    @logger.catch(exclude=BaseSecurityException, reraise=True, onerror=services_pipeline_logger.service.onerror)
    def set_token_data_to_response_cookie(self, response: Response, token_data: SecurityTokenData) -> None:
        """
        Задать токены в куки HTTP ответа (см. self.create_token_data)

        :param response: HTTP ответ
        :param token_data: токены
        :return:
        """
        self._set_access_token_to_response_cookie(response=response, access_token=token_data.access_token)
        self._set_refresh_token_to_response_cookie(response=response, refresh_token=token_data.refresh_token)
