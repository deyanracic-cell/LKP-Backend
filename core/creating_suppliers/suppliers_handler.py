from dataclasses import dataclass
from typing import List

from core.auth.models import User
from core.base.models import Supplier
from core.creating_suppliers.mail_handler import MailHandler
from core.creating_suppliers.schemes import SuppliersReqScheme
from core.srv.config import EMAIL_LKP_IMAP, EMAIL_LKP, EMAIL_PSW
from core.srv.db.mongodb import engine


@dataclass
class UserSuppliersDBHandler:
    _user_data: SuppliersReqScheme = None

    @property
    def user_data(self):
        return self._user_data

    @user_data.setter
    def user_data(self, user_data: dict):
        self._user_data = SuppliersReqScheme(**user_data)

    async def find_user(self):
        return await engine.find_one(User, User.login == self.user_data.email)

    async def find_suppliers(self):
        return await engine.find_one(counterparty_code=self.user_data.counterparty_code)

    async def create_suppliers_user(self):
        """
        Создать нового пользователя с поставщиком
        """
        user = await engine.find_one(User, User.login == self.user_data.email)

        if not user:
            user = User(
                login=self.user_data.counterparty_code,
                hashed_password=self.user_data.password,
                name=self.user_data.full_name
            )

        user.suppliers.append(self.find_suppliers())

        await engine.save(user)

    async def change_user_suppliers(self):
        """
        Изменить пользователя
        """

        user = await self.find_user()
        user.login = self.user_data.counterparty_code
        user.hashed_password = self.user_data.password
        user.name = self.user_data.full_name

        if not await self.find_suppliers():
            user.suppliers.append(await self.find_suppliers())
        await engine.save(user)

    async def select_save_strategy(self):
        if self.user_data.transaction_type == "Создание":
            await self.create_suppliers_user()
        if self.user_data.transaction_type == "Изменение":
            await self.change_user_suppliers()


async def create_suppliers():
    mail_handler = MailHandler(email=EMAIL_LKP, email_imap=EMAIL_LKP_IMAP, password=EMAIL_PSW)
    user_suppliers_db_handler = UserSuppliersDBHandler()

    for latter in mail_handler.parse_mail():
        user_suppliers_db_handler.user_data = latter
        await user_suppliers_db_handler.select_save_strategy()
