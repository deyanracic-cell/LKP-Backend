import abc
import datetime
import json

from typing import Optional, List

from core.srv.apps.auth.models import User
from core.srv.apps.user_managers.exceptions import UserManagersException
from core.srv.apps.user_managers.schemas.responses import NewUserScheme, NewUserEmailScheme, \
    UserAccessGroupsOperationsScheme
from core.srv.apps.user_managers.user_managers import UserDBManagerForApi, RolesUserManager
from core.srv.config import LKP_1C_URL
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


class AbstractUserManagers(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def create_users_handler(self, users_data: List[NewUserScheme]) -> User:
        """Метод для Создать пользователя"""

    @abc.abstractmethod
    async def update_user_handler(self, users_data: NewUserScheme):
        """Метод для Обновить пользователя"""

    @abc.abstractmethod
    async def update_user_access_groups_handler(self, users_data: UserAccessGroupsOperationsScheme):
        """Метод для Обновить права пользователя"""


class UserManagersService(AbstractUserManagers):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    async def create_users_handler(self, users_data=None):
        user_suppliers_db_handler = UserDBManagerForApi()
        user_suppliers_db_handler.user_db_handler.users_data = [NewUserEmailScheme(**dict(user_data)) for user_data in
                                                                users_data]
        return await user_suppliers_db_handler.create_users()

    async def update_user_handler(self, user_data=None):
        user_suppliers_db_handler = UserDBManagerForApi()
        user_suppliers_db_handler.user_db_handler.user_data = NewUserEmailScheme(**dict(user_data))
        await user_suppliers_db_handler.update_user()

    async def update_user_access_groups_handler(self, user_data=None):
        adding_roles_user_handler = RolesUserManager(user_data=user_data)
        await adding_roles_user_handler.update_user_access_groups()

