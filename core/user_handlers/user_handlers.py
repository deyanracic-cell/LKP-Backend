from dataclasses import dataclass, field
from functools import wraps
from typing import List

from odmantic import query

from core.auth.models import User
from core.srv.security.security import get_password_hash
from core.user_handlers.user_fetch_handlers import MailUserHandler
from core.user_handlers.models import Supplier, AccessGroup, role_codes, AccessGroupOperation
from core.user_handlers.schemes import NewUserEmailScheme, AccessGroupScheme, UserAccessGroupsOperationsScheme
from core.srv.config import CREATING_USER_EMAIL, CREATING_USER_PSW_EMAIL, \
    CREATING_USER_IMAP_EMAIL
from core.srv.db.mongodb import engine


def user_save_decorator(func):
    """
    Декоратор для сохранения юзера и присваивания поставщиков
    """

    @wraps(func)
    async def wrapper(self):
        user = await self.find_user_by_email()

        user = func(self, user)

        try:
            sup_ids = [sup['counterparty_code'] for sup in user.suppliers]
            if self.user_data.counterparty_code not in sup_ids:
                user.suppliers.append(Supplier(**dict(self.user_data)))
            await engine.save(user)

        except AttributeError:
            pass

    return wrapper


@dataclass
class UserDBHandler:
    _user_data: NewUserEmailScheme = None
    _users_data: List[NewUserEmailScheme] = None

    @property
    def user_data(self):
        return self._user_data

    @user_data.setter
    def user_data(self, user_data: NewUserEmailScheme):
        self._user_data = user_data

    @property
    def users_data(self):
        return self._users_data

    @users_data.setter
    def users_data(self, users_data: List[NewUserEmailScheme]):
        self._users_data = users_data

    def add_suppliers_to_user(self, user, user_data: NewUserEmailScheme):
        sup_ids = [sup['counterparty_code'] for sup in user.suppliers]
        if user_data.counterparty_code not in sup_ids:
            user.suppliers.append(Supplier(**dict(self.user_data)))

    async def find_user_by_email(self):
        """
        Найти пользователя по почте
        """
        return await engine.find_one(User, query.or_(User.login == self.user_data.email,
                                                     User.email == self.user_data.email))

    @user_save_decorator
    def create_suppliers_and_user(self, user):
        """
        Создать нового пользователя с поставщиком
        """
        if not user:
            user = User(
                login=self.user_data.email,
                hashed_password=get_password_hash(self.user_data.password),
                name=self.user_data.full_name
            )
        return user

    @user_save_decorator
    def update_user(self, user):
        """
        Изменить пользователя
        """
        try:
            user.hashed_password = get_password_hash(self.user_data.password)
            user.name = self.user_data.full_name
        except AttributeError:
            pass
        finally:
            return user

    async def select_save_or_change_user(self):
        """
        Метод выбора сохранить или изменить пользователя
        """
        if self.user_data.transaction_type == "Добавление":
            await self.create_suppliers_and_user()
        if self.user_data.transaction_type == "Изменение":
            await self.update_user()

    async def create_or_update_user_or_save_user_role(self):
        """
        Метод сохраняющий или изменяющий пользователя для каждого письма или добавляющий права пользователю
        """
        mail_user_handler = MailUserHandler(email=CREATING_USER_EMAIL, email_imap=CREATING_USER_IMAP_EMAIL,
                                            password=CREATING_USER_PSW_EMAIL)
        async for user_data in mail_user_handler.get_users_or_role_data():
            # Подобная логика работы ведет к затруднению добавления нового вида писем
            if isinstance(user_data, list):
                adding_roles_user_handler = AddingRolesUserHandler(roles_schemes=user_data)
                await adding_roles_user_handler.select_add_or_delete_role()
            if isinstance(user_data, NewUserEmailScheme):
                self.user_data = user_data
                await self.select_save_or_change_user()


class UserDBHandlerForApi(UserDBHandler):
    """
    Класс для сохранения пользователей черрез API
    """

    # завязан на конкретную реализацию,
    # а не абстрактный интерфейс, может привести к проблемам если будет меняться класс родитель

    @staticmethod
    def check_for_user(user):
        if user:
            raise ValueError("Пользователь с таким email уже существует")

    @staticmethod
    def check_missing_user(user):
        if not user:
            raise ValueError("Пользователя с таким email не существует")

    @user_save_decorator
    def update_user(self, user):
        """
        Изменить пользователя
        """
        self.check_missing_user(user)
        user.hashed_password = get_password_hash(self.user_data.password)
        user.name = self.user_data.full_name
        return user

    async def create_users(self):
        """
        Функция дли создания пользователей
        """
        users_list = []
        for user_data in self.users_data:
            self.user_data = user_data
            user = await self.find_user_by_email()
            self.check_for_user(user)

            users_list.append(
                User(
                    login=user_data.email,
                    name=user_data.full_name,
                    suppliers=[Supplier(counterparty_code=user_data.counterparty_code)],
                    hashed_password=get_password_hash(user_data.password),
                    email=user_data.email
                )
            )
        return await engine.save_all(users_list)


@dataclass
class AddingRolesUserHandler:
    roles_schemes: List[AccessGroupScheme] = field(default_factory=list)

    @staticmethod
    def check_missing_user(user):
        if not user:
            raise ValueError("Пользователя с таким email не существует")

    async def add_roles_to_user(self, role_scheme: AccessGroupScheme):
        """
        Метод добавления ролей пользователю
        """
        user = await engine.find_one(User, User.login == role_scheme.email)
        if user and (role_scheme.service not in [p.service for p in user.access_groups]):
            user.access_groups.append(
                AccessGroup(service=role_scheme.service, name=role_codes.get(role_scheme.service)))
            user.access_group_operations.append(AccessGroupOperation(type="add", access_group=role_scheme.service))
            await engine.save(user)

    async def delete_user_roles(self, role_scheme: AccessGroupScheme):
        """
        Метод удаления ролей у пользователя
        """
        user = await engine.find_one(User, User.login == role_scheme.email)
        if user:
            user.access_groups = [access_groups for access_groups in
                                  user.access_groups if access_groups.service != role_scheme.service]
            user.access_group_operations.append(AccessGroupOperation(type="delete", access_group=role_scheme.service))
            await engine.save(user)

    async def select_add_or_delete_role(self):
        """
        Метод выбора сохранить или изменить права пользователя
        """
        for role_scheme in self.roles_schemes:
            if role_scheme.transaction_type == "Добавление":
                await self.add_roles_to_user(role_scheme)
            if role_scheme.transaction_type == "Удаление":
                await self.delete_user_roles(role_scheme)

    async def update_user_access_groups(self, user_data: UserAccessGroupsOperationsScheme):
        """
        Метод добавления или изменения прав для api
        """

        user = await engine.find_one(User, query.or_(User.login == user_data.email,
                                                     User.email == user_data.email))
        self.check_missing_user(user)

        for operation in user_data.operations:
            access_group = AccessGroup(service=operation.access_group, name=role_codes.get(operation.access_group))
            if operation.type == "add" and (access_group not in user.access_groups):
                user.access_groups.append(access_group)
            if operation.type == "delete":
                user.access_groups = [perm for perm in user.access_groups if
                                      perm.service != int(operation.access_group)]
            user.access_group_operations.append(AccessGroupOperation(**dict(operation)))
        return await engine.save(user)
