from dataclasses import dataclass
from typing import List

from core.auth.models import User
from core.base.models import Suppliers
from core.creating_suppliers.mail_handler import MailHandler
from core.srv.config import EMAIL_LKP_IMAP, EMAIL_LKP, EMAIL_PSW
from core.srv.db.mongodb import engine


@dataclass
class SuppliersHandler:
    supplier: dict
    user: dict

    @staticmethod
    async def find_suppliers(suppliers: Suppliers):
        return await engine.find_one(counterparty_code=suppliers)

    async def add_suppliers_to_user(self, user_data: Suppliers):

        user = User(login=user_data.counterparty_code, hashed_password=user_data.password)
        user.suppliers.pop(self.supplier)
        await engine.save(user)


async def create_suppliers():
    mail_handler = MailHandler(email=EMAIL_LKP, email_imap=EMAIL_LKP_IMAP, password=EMAIL_PSW)
    await engine.save_all(Suppliers(**sup) for sup in mail_handler.parse_mail())


