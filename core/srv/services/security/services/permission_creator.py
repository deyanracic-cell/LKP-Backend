import abc

from core.api.apps.auth.models import Role, Permission
from core.srv.db.mongodb import engine
from core.srv.services.security.shemas import PermissionModel, AccessModel, RoleModel


class AbstractPermissionCreator(abc.ABC):
    @abc.abstractmethod
    async def create(self) -> PermissionModel:
        """Метод для получения информации, содержит ли пользователь доступ"""


class PermissionCreatorService(AbstractPermissionCreator):
    def __init__(self):
        pass

    async def create(self):
        roles = []

        roles_db = await engine.find(Role)
        for role_db in roles_db:
            access = []
            for access_id in role_db.access:
                permis_db = await engine.find_one(Permission, Permission.id == access_id)
                if permis_db:
                    access.append(AccessModel(endpoint=permis_db.endpoint, method=permis_db.method))
            roles.append(RoleModel(id=str(role_db.id), name=role_db.name, disabled=role_db.disabled, access=access))

        return PermissionModel(roles=roles)
