from dataclasses import dataclass
from functools import wraps

from core.auth.models import User
from core.base.models import Supplier
from core.creating_suppliers.adding_user_handlers import MailUserHandler, UserGetStrategy
from core.creating_suppliers.schemes import SuppliersReqScheme
from core.srv.config import EMAIL_LKP_IMAP, EMAIL_LKP, EMAIL_PSW
from core.srv.db.mongodb import engine


async def user_save_decorator(func):
    """
    Декоратор для сохранения юзера
    """

    @wraps(func)
    async def wrapper(self):
        user = await self.find_user_by_email()
        supplier = await self.save_supplier()

        user = func(user)

        if supplier.counterparty_code not in user.suppliers:
            user.suppliers.append(supplier.counterparty_code)
        await engine.save(user)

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

    async def get_user_data(self):
        await self.strategy.get_adding_user_object()


@dataclass
class UserSuppliersDBHandler:
    _user_data: SuppliersReqScheme = None

    @property
    def user_data(self):
        return self._user_data

    @user_data.setter
    def user_data(self, user_data: dict):
        self._user_data = SuppliersReqScheme(**user_data)

    async def find_user_by_email(self):
        """
        Найти пользователя по почте
        """
        return await engine.find_one(User, User.login == self.user_data.email)

    async def find_suppliers_by_code(self):
        """
        Найти поставщика с помощью кода
        """
        return await engine.find_one(Supplier, counterparty_code=self.user_data.counterparty_code)

    async def save_supplier(self):
        """
        Сохранение поставщика
        """
        return await engine.save(**dict(self._user_data))

    @user_save_decorator
    async def create_suppliers_and_user(self, user):
        """
        Создать нового пользователя с поставщиком
        """

        if not user:
            user = User(
                login=self.user_data.counterparty_code,
                hashed_password=self.user_data.password,
                name=self.user_data.full_name
            )

        await engine.save(user)
        return user

    @user_save_decorator
    async def change_suppliers_user(self, user):
        """
        Изменить пользователя
        """
        try:
            user.login = self.user_data.counterparty_code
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
        if self.user_data.transaction_type == "Создание":
            await self.create_suppliers_and_user()
        if self.user_data.transaction_type == "Изменение":
            await self.change_suppliers_user()

    async def create_or_update_user(self):
        """
        Метод сохраняющий или изменяющий пользователя для каждого письма
        """
        user_get_context = UserGetContext()
        user_get_context.strategy = MailUserHandler(email=EMAIL_LKP, email_imap=EMAIL_LKP_IMAP, password=EMAIL_PSW)

        async for user_data in user_get_context.get_user_data():
            self.user_data = user_data
            await self.select_save_or_change_user()
