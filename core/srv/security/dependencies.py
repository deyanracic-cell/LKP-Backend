from typing import Tuple

from dependency_injector.wiring import Provide
from fastapi import Request
from starlette.exceptions import HTTPException

from core.api.apps.auth.models import User
from core.srv.services.security.containers import SecurityAppContainer
from core.srv.services.security.exceptions import (
    CriticalTokenSecurityException,
    NoAuthHeaderInRequestException,
    NotExpectedTokenTypeException,
    TokenIsExpiredException,
    UnsupportedAuthSchemaException,
    WrongFullTokenException,
)
from core.srv.services.security.services.security import SecurityService
from core.srv.services.security.services.user_security import UserSecurityService
from core.srv.services.users.containers import UsersAppContainer
from core.srv.services.users.services.user import UserService


class RequestVerificationService:
    """
    Сервис проверки запросов для методов API
    """

    _user_service: UserService = Provide[UsersAppContainer.user_service]

    _security_service: SecurityService = Provide[SecurityAppContainer.security_service]
    _user_security_service: UserSecurityService = Provide[SecurityAppContainer.user_security_service]

    @classmethod
    async def _verify_token_header(cls, request: Request) -> Tuple[str, str]:
        try:
            full_token = cls._security_service.get_full_token_by_request_headers(request=request)
        except NoAuthHeaderInRequestException:
            raise HTTPException(status_code=401, detail="Запрещен анонимный доступ")

        try:
            auth_schema, token = cls._security_service.get_parsed_full_token(full_token=full_token)
        except WrongFullTokenException:
            raise HTTPException(status_code=401, detail="Неверный формат токена")

        try:
            cls._security_service.verify_auth_schema(auth_schema=auth_schema)
        except UnsupportedAuthSchemaException:
            raise HTTPException(status_code=401, detail="Неверный формат токена")

        try:
            cls._security_service.verify_access_token(access_token=token)
        except TokenIsExpiredException:
            raise HTTPException(status_code=401, detail="Истек срок действия токена")
        except NotExpectedTokenTypeException:
            raise HTTPException(status_code=401, detail="Неверный токен")
        except CriticalTokenSecurityException:
            raise HTTPException(status_code=401, detail="Неавторизованный пользователь")

        return auth_schema, token

    @classmethod
    async def _get_user_by_token(cls, token: str) -> User:
        try:
            user = await cls._user_security_service.get_user_by_token(token)
        except Exception:
            raise HTTPException(status_code=401, detail="Неавторизованный пользователь")

        return user

    @classmethod
    async def _has_access(cls, user: User, request: Request):
        has_access = await cls._user_security_service.has_access_by_request(user=user, request=request)
        if not has_access:
            raise HTTPException(status_code=403, detail="Нет прав на операцию")

    @classmethod
    async def verify_token_header(cls, request: Request):
        """
        Проверка доступа по токену в заголовке запроса, проверка прав на ресурс
        """

        _, token = await cls._verify_token_header(request=request)

        user = await cls._get_user_by_token(token=token)

        await cls._has_access(user=user, request=request)

    @classmethod
    async def verify_token_auth(cls, request: Request):
        """
        Проверка доступа по токену в заголовке запроса
        """

        _, token = await cls._verify_token_header(request=request)

        await cls._get_user_by_token(token=token)

    @classmethod
    async def verify_token_header_with_user_registration(cls, request: Request):
        """
        Проверка доступа по токену в заголовке запроса + проверка того, что пользователь
        завершил регистрацию полностью
        """

        _, token = await cls._verify_token_header(request=request)

        user = await cls._get_user_by_token(token=token)

        await cls._has_access(user=user, request=request)

        is_user_register_completed = cls._user_service.is_user_register_completed(user=user)
        if not is_user_register_completed:
            raise HTTPException(status_code=403, detail="Нет прав на операцию")
