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
Permission(endpoint='admin', method='DELETE')
                   ]
    await engine.save_all(permissions)
    permis = await engine.find(Permission)
    permis_list = []
    for i in permis:
        permis_list.append(i.id)
    role = Role(name="admin", access=permis_list)
    role1 = await engine.save(role)
    user = User(login="admin",
                hashed_password=get_password_hash("admin"),
                roles=[role1.id])

    await engine.save(user)


async def transfer(url=TRANSFER_URL) -> None:
    r = requests.post(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)