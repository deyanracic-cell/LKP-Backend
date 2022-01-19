from typing import List

from core.srv.db.mongodb import engine
from core.user_handlers.models import AccessGroup, User1CRole
from core.user_handlers.schemes import NewUserEmailScheme, NewUserScheme, UserAccessGroupsOperationsScheme
from core.user_handlers.user_handlers import UserDBHandler


async def create_users_service(users_data: List[NewUserScheme]):
    user_suppliers_db_handler = UserDBHandler(
        _users_data=[NewUserEmailScheme(**dict(user_data)) for user_data in users_data])
    await user_suppliers_db_handler.create_users()


async def update_user_service(user_data: NewUserScheme):
    user_suppliers_db_handler = UserDBHandler(_user_data=NewUserEmailScheme(**dict(user_data)))
    await user_suppliers_db_handler.update_user()


async def update_user_access_groups_service(user_data: UserAccessGroupsOperationsScheme):

    user_suppliers_db_handler = UserDBHandler(_user_data=NewUserEmailScheme(**dict(user_data)))
    user = await user_suppliers_db_handler.find_user_by_email()

    for operation in user_data.operations:
        if operation.type == "add":
            user.permissions_1c.append(User1CRole(service=operation.access_group))
        if operation.type == "delete":
            user.permissions_1c = [perm for perm in user.permissions_1c if perm.service != operation.access_group]

    await engine.save_all([AccessGroup(**dict(o)) for o in user_data.operations])
