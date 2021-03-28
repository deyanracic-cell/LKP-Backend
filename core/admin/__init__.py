from core.admin.routes.users_roles import router as users_roles_roter
from core.admin.routes.banners import router as banner_roter


def include_admin_routes(app):
    app.include_router(users_roles_roter, prefix='/admin', tags=["admin/users"])
    app.include_router(banner_roter, prefix='/admin/banners', tags=["admin/banners"])
