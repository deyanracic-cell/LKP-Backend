from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse

from core.admin_panel.banners import router as banner_router
from core.admin_panel.documents import router as documents_router
from core.admin_panel.legitimacy import router as legitimacy_router
from core.admin_panel.users_roles import router as users_roles_router
from core.admin_panel.instructions import router as instructions_router
from core.admin_panel.upload_files import router as upload_files_routers
from core.api.apps.auth.routes import api_refresh
from core.srv.config import UNAUTHORIZED_ZONE, AUTHORIZED_ZONE, AUTHORIZED_PATH, PREFIX_ADMIN
from core.srv.permissions import Permission as PermissionRouter
from core.srv.services.security.dependencies import (endpoint, user_authorized, user_has_access, user_authorized_refresh)
from core.srv.services.security.token import decode_token
from core.api.apps.auth.schemas.body import RefreshBody


class LoginRedirect:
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

    @staticmethod
    async def response_or_redirect(request: Request, call_next):
        endpnt = endpoint(request)
        if endpnt in UNAUTHORIZED_ZONE or request.headers.get('authorization'):
            response = await call_next(request)
            return response

        for reg_path in AUTHORIZED_PATH:
            if reg_path.match(request.url.path):
                token = request.cookies.get('token')
                refresh_token = request.cookies.get('refresh')

                if not token:
                    return RedirectResponse(f'{PREFIX_ADMIN}/login', status_code=303)

                user = await user_authorized(token)

                if not user and refresh_token:
                    user = await user_authorized_refresh(refresh_token)

                if not user:
                    return RedirectResponse(f'{PREFIX_ADMIN}/login', status_code=303)

                if not await user_has_access(request, user):
                    request.state.error = "Нет прав на операцию"
                    return JSONResponse(status_code=401, content={"error": "Нет прав на операцию"})

                res = None
                try:
                    decode_token(token)
                except Exception:
                    if refresh_token:
                        res = await api_refresh(body=RefreshBody(refreshToken=refresh_token))
                    else:
                        return RedirectResponse(f'{PREFIX_ADMIN}/login', status_code=303)
                response = await call_next(request)
                if res and 'data' in res:
                    response.set_cookie(key="token", value=res['data']['accessToken'])
                    response.set_cookie(key="refresh", value=res['data']['refreshToken'])

                return response

        response = await call_next(request)
        return response
