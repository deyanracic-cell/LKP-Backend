from dataclasses import dataclass, field
from functools import wraps
from typing import List

from odmantic import query

from core.auth.models import User
from core.user_handlers.user_fetch_handlers import MailUserHandler
from core.user_handlers.models import Supplier, User1CRole, role_codes
from core.user_handlers.schemes import NewUserSupplierScheme, User1CRoleScheme
from core.srv.config import EMAIL_LKP_IMAP, EMAIL_LKP, EMAIL_PSW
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
class UserSuppliersDBHandler:
    _user_data: NewUserSupplierScheme = None
    _users_data: List[NewUserSupplierScheme] = None

    @property
    def user_data(self):
        return self._user_data

    @user_data.setter
    def user_data(self, user_data: NewUserSupplierScheme):
        self._user_data = user_data

    @property
    def users_data(self):
        return self._users_data

    @users_data.setter
    def users_data(self, users_data: List[NewUserSupplierScheme]):
        self._users_data = users_data

    def add_suppliers_to_user(self, user, user_data: NewUserSupplierScheme):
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
                hashed_password=self.user_data.password,
                name=self.user_data.full_name
            )
        return user

    @user_save_decorator
    def change_suppliers_user(self, user):
        """
        Изменить пользователя
        """
        try:
            user.hashed_password = self.user_data.password
            user.name = self.user_data.full_name
        except AttributeError:
            pass
        finally:
            return user

    async def create_users(self):
        """
        Функция дли создания пользователя
        """
        users_list = [User(**{
            "login": u.email,
            "name": u.full_name,
            "hashed_password": u.password,
            "email": u.email,
        }) for u in self.users_data]
        await engine.save_all(users_list)

    async def select_save_or_change_user(self):
        """
        Метод выбора сохранить или изменить пользователя
        """
        if self.user_data.transaction_type == "Добавление":
            await self.create_suppliers_and_user()
        if self.user_data.transaction_type == "Изменение":
            await self.change_suppliers_user()

    async def create_or_update_user_or_save_user_role(self):
        """
        Метод сохраняющий или изменяющий пользователя для каждого письма или добавляющий права пользователю
        """
        mail_user_handler = MailUserHandler(email=EMAIL_LKP, email_imap=EMAIL_LKP_IMAP, password=EMAIL_PSW)

        async for user_data in mail_user_handler.get_users_or_role_data():
            # Подобная логика работы ведет к затруднению добавления новго вида писем
            if isinstance(user_data, list):
                adding_roles_user_handler = AddingRolesUserHandler(roles_schemes=user_data)
                await adding_roles_user_handler.add_roles_to_user()
            if isinstance(user_data, NewUserSupplierScheme):
                self.user_data = user_data
                await self.select_save_or_change_user()


@dataclass
class AddingRolesUserHandler:
    roles_schemes: List[User1CRoleScheme] = field(default_factory=list)

    async def add_roles_to_user(self):
        for role_scheme in self.roles_schemes:
            user = await engine.find_one(User, User.login == role_scheme.email)
            if user and (role_scheme.service not in [p.service for p in user.permissions_1c]):
                user.permissions_1c.append(
                    User1CRole(service=role_scheme.service, name=role_codes[role_scheme.service]))
                await engine.save(user)
