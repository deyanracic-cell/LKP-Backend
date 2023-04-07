"""
Функции для работы с БД
"""
from core.api.apps.auth.models import Permission, Role, User
from core.srv.db.mongodb import engine
from core.srv.security.security import get_password_hash


async def first_config() -> None:
    permissions = [
        Permission(endpoint='admin', method='GET'),
        Permission(endpoint='admin', method='POST'),
        Permission(endpoint='admin', method='PUT'),
        Permission(endpoint='admin', method='DELETE'),
        Permission(endpoint='comm', method='GET'),
        Permission(endpoint='comm', method='POST'),
        Permission(endpoint='comm', method='PUT'),
        Permission(endpoint='comm', method='DELETE')
    ]
    await engine.save_all(permissions)
    admin_perms = await engine.find(Permission)
    comm_perms = await engine.find(Permission, Permission.endpoint == 'comm')

    perms_list = []
    for i in admin_perms:
        perms_list.append(i.id)

    comm_perms_list = []
    for i in comm_perms:
        comm_perms_list.append(i.id)

    role = Role(name="admin", access=perms_list)
    comm_role = Role(name="common", access=comm_perms_list)
    await engine.save(comm_role)
    admin_role = await engine.save(role)
    user = User(login="admin",
                hashed_password=get_password_hash("admin"),
                roles=[admin_role.id])
    await engine.save(user)

