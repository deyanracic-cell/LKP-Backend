import abc

from core.srv.services.security.cache import AbstractPermissionsCache
from core.srv.services.security.services.permission_creator import AbstractPermissionCreator


class AbstractSecurity(abc.ABC):
    cache: AbstractPermissionsCache
    permission_creator: AbstractPermissionCreator

    @abc.abstractmethod
    async def user_has_access(self, user, endpoint: str, method: str):
        """Метод для получения информации, содержит ли пользователь доступ"""


class SecurityService(AbstractSecurity):

    def __init__(self, cache_container, permission_creator_container):
        self.cache = cache_container.service()
        self.permission_creator = permission_creator_container.service()

    async def user_has_access(self, user, endpoint: str, method: str):
        if user.roles is None:
            return False

        permissions = await self.cache.get_permissions()

        if permissions is None:
            permissions = await self.permission_creator.create()
            await self.cache.set_permissions(permissions)

        for role_id in user.roles:
            role = list(filter(lambda role_cache: role_cache.id == str(role_id), permissions.roles))
            if len(role) > 0:
                for permission in role[0].access:
                    if endpoint == permission.endpoint and method == permission.method:
                        return True

        return False
