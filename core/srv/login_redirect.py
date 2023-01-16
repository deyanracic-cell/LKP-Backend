from dependency_injector.wiring import Provide
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse

from core.srv.config import UNAUTHORIZED_ZONE, AUTHORIZED_PATH, AUTH_HEADER_NAME, PREFIX_ADMIN, AUTHORIZED_ZONE
from core.srv.func.url import get_endpoint_by_request
from core.srv.services.security.containers import SecurityAppContainer
from core.srv.services.security.exceptions import TokenIsExpiredException, NoAuthCookieInRequestException
from core.srv.services.security.services.security import SecurityService
from core.srv.services.security.services.user_security import UserSecurityService
from core.admin_panel.banners import router as banner_router
from core.admin_panel.documents import router as documents_router
from core.admin_panel.legitimacy import router as legitimacy_router
from core.admin_panel.users_roles import router as users_roles_router
from core.admin_panel.instructions import router as instructions_router
from core.admin_panel.upload_files import router as upload_files_routers
from core.srv.permissions import Permission as PermissionRouter


class LoginRedirect:
    """
    Класс проверки прав доступа и редиректа на страницу авторизации (Админка)
    """

    # ToDo Этот сервис необходим только при работе с админкой,
    #  у роутов админки и API на данный момент нет префикса,
    #  позволяющего отличать их друг от друга. Либо как-то иначе это нужно решить.

    # ToDo Разобраться с UNAUTHORIZED_ZONE. Сейчас в нем намешаны роуты админки, API, статики, документации.
    #  Нужно с этим разобраться, т.к. у роутов API есть свои проверки доступа и админке не надо туда лезть.

    security_service: SecurityService = Provide[SecurityAppContainer.security_service]
    user_security_service: UserSecurityService = Provide[SecurityAppContainer.user_security_service]

    def __init__(self, app: FastAPI):
        """
        Инициализация
        """
        app.include_router(users_roles_router, prefix=f'{PREFIX_ADMIN}', tags=["admin/users", AUTHORIZED_ZONE])
        app.include_router(banner_router, prefix=f'{PREFIX_ADMIN}/banners', tags=["admin/banners", AUTHORIZED_ZONE])
        app.include_router(legitimacy_router, prefix=f'{PREFIX_ADMIN}/legitimacy', tags=["admin/legitimacy",
                                                                                         AUTHORIZED_ZONE])
        app.include_router(instructions_router, prefix=f'{PREFIX_ADMIN}/instructions', tags=["admin/instructions",
                                                                                             AUTHORIZED_ZONE])
        app.include_router(documents_router, prefix=f'{PREFIX_ADMIN}/documents', tags=["admin/documents",
                                                                                       AUTHORIZED_ZONE])
        app.include_router(upload_files_routers, prefix=f'{PREFIX_ADMIN}/upload_files', tags=["admin/upload_files",
                                                                                       AUTHORIZED_ZONE])

        # подключаем роутеры, в которых особые разрешения
        PermissionRouter(app)

        self.init_middleware(app)

    def init_middleware(self, app: FastAPI):
        @app.middleware("http")
        async def login_redirect(request: Request, call_next):
            """
            Мидл для контроля доступа в админке
            """
            return await self.response_or_redirect(request, call_next)

    @classmethod
    async def _admin_panel_authorized_path_middleware(cls, request: Request, call_next):
        for reg_path in AUTHORIZED_PATH:
            if reg_path.match(request.url.path):

                try:
                    token = cls.security_service.get_access_token_by_request_cookies(request)
                except NoAuthCookieInRequestException:
                    return RedirectResponse("/login", status_code=303)

                try:
                    refresh_token = cls.security_service.get_refresh_token_by_request_cookies(request)
                except NoAuthCookieInRequestException:
                    refresh_token = None

                # данные с новыми токенами
                new_token_data = None

                # получение пользователя по токену доступа (
                try:
                    user = await cls.user_security_service.get_user_by_token(token=token)
                except TokenIsExpiredException:
                    # истек срок действия access токена

                    # пытаюсь обновить токены по refresh токену
                    try:
                        new_token_data = await cls.user_security_service \
                            .create_token_data_by_refresh_token(refresh_token=refresh_token)
                    except Exception:
                        # значит какие-то проблемы с refresh токеном (истек срок действия или он невалидный)
                        # в любом случае заворачиваем запрос и отправляем на страницу авторизации
                        return RedirectResponse("/login", status_code=303)

                    # если токены успешно обновлены, значит refresh токен валиден и по нему можно получить пользователя
                    try:
                        user = await cls.user_security_service.get_user_by_token(token=refresh_token)
                    except Exception:
                        # incredible case
                        return RedirectResponse("/login", status_code=303)

                except Exception:
                    # серьезные проблемы с токеном => отправляем на страницу авторизации
                    return RedirectResponse("/login", status_code=303)

                has_access = await cls.user_security_service.has_access_by_request(user=user, request=request)
                if not has_access:
                    request.state.error = "Нет прав на операцию"
                    return JSONResponse(status_code=401, content={"error": "Нет прав на операцию"})

                response = await call_next(request)

                # если они отличные от None, значит произошло обновление токенов по refresh токену
                # и значит их нужно записать в куки
                if new_token_data is not None:
                    cls.security_service.set_token_data_to_response_cookie(response=response, token_data=new_token_data)

                return response

    @classmethod
    async def response_or_redirect(cls, request: Request, call_next):
        endpoint = get_endpoint_by_request(request)

        if (endpoint not in UNAUTHORIZED_ZONE) and (AUTH_HEADER_NAME not in request.headers):
            response = await cls._admin_panel_authorized_path_middleware(request=request,
                                                                         call_next=call_next)

            # если роут не находится в UNAUTHORIZED_ZONE и не находится в AUTHORIZED_ZONE, то значит доступ разрешен
            if response is None:
                response = await call_next(request)

            return response

        response = await call_next(request)
        return response
