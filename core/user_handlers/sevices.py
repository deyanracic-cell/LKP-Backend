from typing import List

from odmantic import query

from core.auth.models import User
from core.srv.db.mongodb import engine
from core.user_handlers.models import AccessGroup, User1CRole, role_codes
from core.user_handlers.schemes import NewUserEmailScheme, NewUserScheme, UserAccessGroupsOperationsScheme
from core.user_handlers.user_handlers import UserDBHandler


async def find_user_by_email(user_data: UserAccessGroupsOperationsScheme):
    """
    Найти пользователя по почте
    """
    return await engine.find_one(User, query.or_(User.login == user_data.email,
                                                 User.email == user_data.email))


async def create_users_service(users_data: List[NewUserScheme]):
    """
    Создать пользователя
    """
    user_suppliers_db_handler = UserDBHandler(
        _users_data=[NewUserEmailScheme(**dict(user_data)) for user_data in users_data])
    return await user_suppliers_db_handler.create_users()


async def update_user_service(user_data: NewUserScheme):
    """
    Обновить пользователя
    """
    user_suppliers_db_handler = UserDBHandler(_user_data=NewUserEmailScheme(**dict(user_data)))
    await user_suppliers_db_handler.update_user()


async def update_user_access_groups_service(user_data: UserAccessGroupsOperationsScheme):
    """
    Обновить права пользователя
    """
    user = await find_user_by_email(user_data)

    for operation in user_data.operations:
        access_group = User1CRole(service=operation.access_group, name=role_codes.get(operation.access_group))
        if operation.type == "add" and (access_group not in user.permissions_1c):
            user.permissions_1c.append(access_group)
        if operation.type == "delete":
            user.permissions_1c = [perm for perm in user.permissions_1c if perm.service != operation.access_group]
    await engine.save(user)
    return await engine.save_all([AccessGroup(**dict(o)) for o in user_data.operations])
