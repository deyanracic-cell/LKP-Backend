"""
Функции для работы с БД
"""
import requests
from core.srv.db.mongodb import engine
from ...auth.models import Permission, Role, User
from ..config import HEADERS, TRANSFER_URL
from ..security.security import get_password_hash
import ast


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


async def transfer(url=TRANSFER_URL) -> None:
    r = requests.post(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)


                #
                # {'resultCode': 1,
                # 'messages': 'Упал сервер 1с',
                # 'data': data}

    # data = {
    #     users: {
    #         user1:
    #
    #
    #     },
    #     products: {
    #         product1:
    #
    #     }
    # }