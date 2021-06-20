from core.admin.routes.users_roles import router as users_roles_router
from core.admin.routes.banners import router as banner_router
from fastapi import Depends

from core.srv.config import SRV_PREFIX
from core.srv.security.dependencies import verify_token_cookie


def include_admin_routes(app):
    app.include_router(users_roles_router, prefix=f'{SRV_PREFIX}/admin', tags=["admin/users"], dependencies=[Depends(verify_token_cookie)])
    app.include_router(banner_router, prefix=f'{SRV_PREFIX}/admin/banners', tags=["admin/banners"], dependencies=[Depends(verify_token_cookie)])
