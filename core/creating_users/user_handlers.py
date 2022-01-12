from dataclasses import dataclass, field
from functools import wraps
from typing import List

from odmantic import query

from core.auth.models import User
from core.creating_users.user_fetch_handlers import UserGetStrategy, MailUserHandler
from core.creating_users.models import Supplier, User1CRole, role_codes
from core.creating_users.schemes import NewUserSupplierScheme, User1CRoleScheme
from core.srv.config import EMAIL_LKP_IMAP, EMAIL_LKP, EMAIL_PSW
from core.srv.db.mongodb import engine


def user_save_decorator(func):
    """
    Декоратор для сохранения юзера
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
class UserGetContext:
    """
    Контекст выбора алгоритма получения пользователя
    """

    _strategy: UserGetStrategy = None

    @property
    def strategy(self) -> UserGetStrategy:
        return self._strategy

    @strategy.setter
    def strategy(self, strategy) -> None:
        self._strategy = strategy

    def get_users_or_role_data(self):
        return self.strategy.get_users_or_role_data()


@dataclass
class UserSuppliersDBHandler:
    _user_data: NewUserSupplierScheme = None

    @property
    def user_data(self):
        return self._user_data

    @user_data.setter
    def user_data(self, user_data: NewUserSupplierScheme):
        self._user_data = user_data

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
        user_get_context = UserGetContext()
        user_get_context.strategy = MailUserHandler(email=EMAIL_LKP, email_imap=EMAIL_LKP_IMAP, password=EMAIL_PSW)

        async for user_data in user_get_context.get_users_or_role_data():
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
