from motor.motor_asyncio import AsyncIOMotorClient
from odmantic import AIOEngine

from ...auth.models import Permission, Role, User
from ..config import DB_NAME
from ..security.security import get_password_hash

engine = AIOEngine(motor_client=AsyncIOMotorClient(), database=DB_NAME)


async def first_config():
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

