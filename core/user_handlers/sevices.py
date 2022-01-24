from typing import List

from celery_mongo.tasks import user_to_1c_task
from core.user_handlers.schemes import NewUserEmailScheme, NewUserScheme, UserAccessGroupsOperationsScheme
from core.user_handlers.user_handlers import UserDBHandlerForApi, RolesUserHandler


async def create_users_service(users_data: List[NewUserScheme]):
    """
    Создать пользователя
    """
    user_suppliers_db_handler = UserDBHandlerForApi()
    user_suppliers_db_handler.user_db_handler.users_data = [NewUserEmailScheme(**dict(user_data)) for user_data in
                                                            users_data]
    return await user_suppliers_db_handler.create_users()


async def update_user_service(user_data: NewUserScheme):
    """
    Обновить пользователя
    """
    user_suppliers_db_handler = UserDBHandlerForApi()
    user_suppliers_db_handler.user_db_handler.user_data = NewUserEmailScheme(**dict(user_data))
    await user_suppliers_db_handler.update_user()


async def update_user_access_groups_service(user_data: UserAccessGroupsOperationsScheme):
    """
    Обновить права пользователя
    """
    adding_roles_user_handler = RolesUserHandler(user_data=user_data)
    await adding_roles_user_handler.update_user_access_groups()
