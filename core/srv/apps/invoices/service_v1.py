import abc
import datetime
from typing import Union, Optional
from core.srv.apps.invoices.schemas.data import InvoiceData, InvoicesRegisterData
from core.srv.config import LKP_1C_URL
from core.srv.func.func import request_post_to_1c_with_body


class AbstractInvoice(abc.ABC):
    @abc.abstractmethod
    async def get_invoices(self, supplier_id: str = None,
                           date_from: Optional[datetime.date] = None,
                           date_to: Optional[datetime.date] = None) -> [InvoiceData]:
        """Метод для получения списка накладных"""

    @abc.abstractmethod
    async def get_invoice(self, id: str = None) -> InvoiceData:
        """Метод для получения данных накладной"""


class InvoiceService(AbstractInvoice):

    def __init__(self):
        pass

    async def get_invoices(self, supplier_id=None, date_from=None, date_to=None):
        data = [InvoiceData(id='12345678', number=1000000)]

        return data

    async def get_invoice(self, supplier_id=None, date_from=None, date_to=None):
        data = InvoiceData(id='12345678', number=1000000)

        return data


class AbstractRegister(abc.ABC):
    @abc.abstractmethod
    async def get_invoices_registers(self, supplier_id: str = None,
                                     date_from: Optional[datetime.date] = None,
                                     date_to: Optional[datetime.date] = None) -> [InvoiceData]:
        """Метод для получения списка реестров накладных"""

    @abc.abstractmethod
    async def get_invoices_register(self, id: str = None) -> InvoiceData:
        """Метод для получения данных реестра накладных"""

    @abc.abstractmethod
    async def save_register(self, body):
        """Метод для сохранения реестра накладных"""

    @abc.abstractmethod
    async def send_register(self, body):
        """Метод для отправки реестра накладных на обработку в бухгалтерию"""


class RegisterService(AbstractRegister):

    def __init__(self):
        pass

    async def get_invoices_registers(self, supplier_id=None, date_from=None, date_to=None):
        data = [InvoiceData(id='12345678', number=1000000)]

        return data

    async def get_invoices_register(self, supplier_id=None, date_from=None, date_to=None):
        data = InvoiceData(id='12345678', number=1000000)

        return data

    async def save_register(self, body):
        url = f"{LKP_1C_URL}invoices/register"
        content = await request_post_to_1c_with_body(body.json(), url)

        return content

    async def send_register(self, body):
        url = f"{LKP_1C_URL}invoices/register/send"
        content = await request_post_to_1c_with_body(body.json(), url)

        return content
