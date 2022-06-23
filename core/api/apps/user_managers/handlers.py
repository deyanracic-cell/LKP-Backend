from typing import List

from core.api.apps.user_managers.schemas.responses import NewUserEmailScheme, NewUserScheme, \
    UserAccessGroupsOperationsScheme
from core.api.apps.user_managers.user_managers import UserDBManagerForApi, RolesUserManager


async def create_users_handler(users_data: List[NewUserScheme]):
    """
    Создать пользователя
    """
    user_suppliers_db_handler = UserDBManagerForApi()
    user_suppliers_db_handler.user_db_handler.users_data = [NewUserEmailScheme(**dict(user_data)) for user_data in
                                                            users_data]
    return await user_suppliers_db_handler.create_users()


async def update_user_handler(user_data: NewUserScheme):
    """
    Обновить пользователя
    """
    user_suppliers_db_handler = UserDBManagerForApi()
    user_suppliers_db_handler.user_db_handler.user_data = NewUserEmailScheme(**dict(user_data))
    await user_suppliers_db_handler.update_user()


async def update_user_access_groups_handler(user_data: UserAccessGroupsOperationsScheme):
    """
    Обновить права пользователя
    """
    adding_roles_user_handler = RolesUserManager(user_data=user_data)
    await adding_roles_user_handler.update_user_access_groups()
    
