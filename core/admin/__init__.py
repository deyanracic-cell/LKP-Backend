from core.admin.routes.users_roles import router as users_roles_router
from core.admin.routes.banners import router as banner_router


def include_admin_routes(app):
    app.include_router(users_roles_router, prefix='/admin', tags=["admin/users"])
    app.include_router(banner_router, prefix='/admin/banners', tags=["admin/banners"])
