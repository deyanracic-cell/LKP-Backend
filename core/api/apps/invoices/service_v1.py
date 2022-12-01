import abc
import datetime
import json

from typing import Optional, List
from core.api.apps.invoices.exceptions import RegisterWithoutStatusException, RegisterWithoutIdException, \
    InvoicesException
from core.api.apps.invoices.schemas.body import DocumentsCheckBody
from core.api.apps.invoices.schemas.data import InvoiceData, InvoicesRegisterData, InvoicesRegisterStatusData, \
    InvoicesStatisticData, InvoicesFiltersData
from core.srv.config import LKP_1C_URL
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


class AbstractInvoice(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_filters(self, supplier_id: str = None,
                          date_from: Optional[datetime.date] = None,
                          date_to: Optional[datetime.date] = None,
                          with_errors: Optional[bool] = True,
                          params: Optional[dict] = None) -> InvoicesFiltersData:
        """Метод для получения списков доступных значений фильтров"""

    @abc.abstractmethod
    async def get_invoices(self, supplier_id: str = None,
                           date_from: Optional[datetime.date] = None,
                           date_to: Optional[datetime.date] = None,
                           with_errors: Optional[bool] = True,
                           params: Optional[dict] = None) -> [InvoiceData]:
        """Метод для получения списка накладных"""

    @abc.abstractmethod
    async def get_invoices_excel(self, supplier_id: str = None,
                                 date_from: Optional[datetime.date] = None,
                                 date_to: Optional[datetime.date] = None,
                                 with_errors: Optional[bool] = True,
                                 params: Optional[dict] = None) -> str:
        """Метод для получения отчета excel по накладным"""

    @abc.abstractmethod
    async def get_invoice_excel(self, invoice_id: str) -> str:
        """Метод для получения счет фактуры excel по накладной"""

    @abc.abstractmethod
    async def get_invoice(self, id: str = None) -> InvoiceData:
        """Метод для получения данных накладной"""


class InvoiceService(AbstractInvoice):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if isinstance(content, bytes):
            return

        if not content:
            raise Exception(f'при получении с-ф произошла ошибка')

        if not isinstance(content, dict) and content.status_code == 400:
            raise InvoicesException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise InvoicesException(*content.get('messages'))

        data = content.get('data')

        if data is None:
            raise InvoicesException('при получении с-ф произошла ошибка')

    async def get_filters(self, supplier_id=None,
                          date_from=None,
                          date_to=None,
                          with_errors=True,
                          params: Optional[dict] = None):
        url = f"{LKP_1C_URL}invoices/filters/{supplier_id}/{date_from}/{date_to}/{with_errors}"
        content = await self.__client1C.get(url, MethodResult.Data, params=params)

        self._validate(content)

        return content.get('data')

    async def get_invoices(self, supplier_id=None,
                           date_from=None,
                           date_to=None,
                           with_errors=True,
                           params: Optional[dict] = None):
        url = f"{LKP_1C_URL}invoices/documents/invoices/{supplier_id}/{date_from}/{date_to}/{with_errors}"
        content = await self.__client1C.get(url, MethodResult.Data, params=params)

        self._validate(content)

        return content.get('data')

    async def get_invoices_excel(self, supplier_id=None,
                                 date_from=None,
                                 date_to=None,
                                 with_errors=True,
                                 params: Optional[dict] = None):
        url = f"{LKP_1C_URL}invoices/documents/invoicesExcel/{supplier_id}/{date_from}/{date_to}/{with_errors}"
        content = await self.__client1C.get(url, MethodResult.Data, params=params)

        self._validate(content)

        return content.get('data')

    async def get_invoice_excel(self, invoice_id):
        url = f"{LKP_1C_URL}invoices/documents/invoicesExcel/{invoice_id}"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content

    async def get_invoice(self, id=None):
        url = f"{LKP_1C_URL}invoices/documents/invoices/{id}"
        content = await self.__client1C.get(url, MethodResult.Data)

        self._validate(content)

        return content.get('data')


class AbstractRegister(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_invoices_registers(self, supplier_id: str = None,
                                     date_from: Optional[datetime.date] = None,
                                     date_to: Optional[datetime.date] = None) -> [InvoicesRegisterData]:
        """Метод для получения списка реестров накладных"""

    @abc.abstractmethod
    async def get_invoices_register(self, id: str = None) -> InvoicesRegisterData:
        """Метод для получения данных реестра накладных"""

    @abc.abstractmethod
    async def get_invoices_statistic(self, supplier_id: str = None) -> InvoicesStatisticData:
        """Метод для получения статистики сервиса"""

    @abc.abstractmethod
    async def add_register(self, body) -> InvoicesRegisterStatusData:
        """Метод для создания реестра накладных"""

    @abc.abstractmethod
    async def save_register(self, body, id: str = None) -> InvoicesRegisterStatusData:
        """Метод для изменения существующего реестра накладных"""

    @abc.abstractmethod
    async def delete_register(self, id: str) -> bool:
        """Метод для удаления реестра накладных"""

    @abc.abstractmethod
    async def send_register(self, id: str) -> InvoicesRegisterStatusData:
        """Метод для отправки реестра накладных на обработку в бухгалтерию"""

    @abc.abstractmethod
    async def documents_check(self, register_id: str, body: DocumentsCheckBody) -> bool:
        """Метод для проверки возможности добавления ПН в реестр"""


class RegisterService(AbstractRegister):

    @staticmethod
    def _validate(content):
        if not content:
            raise InvoicesException(f'при получении реестров с-ф произошла ошибка')

        if not isinstance(content, dict) and content.status_code == 400:
            raise InvoicesException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise InvoicesException(*content.get('messages'))

        data = content.get('data')

        if data is None:
            raise InvoicesException('при получении реестров с-ф произошла ошибка')

    @staticmethod
    def _register_validate(content):
        if not content:
            raise InvoicesException(f'при получении реестров с-ф произошла ошибка')

        if content.get('error'):
            raise InvoicesException(*content.get('messages'))

        data = content.get('data')

        if data is None:
            raise InvoicesException('при получении реестра накладных произошла ошибка')

        if data.get('id') is None:
            raise RegisterWithoutIdException
        if data.get('status') is None:
            raise RegisterWithoutStatusException

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    async def get_invoices_registers(self, supplier_id=None, date_from=None, date_to=None):
        url = f"{LKP_1C_URL}invoices/documents/registers/{supplier_id}/{date_from}/{date_to}"
        content = await self.__client1C.get(url, MethodResult.Data)

        self._validate(content)

        return content.get('data')

    async def get_invoices_register(self, id=None):
        url = f"{LKP_1C_URL}invoices/documents/registers/{id}"
        content = await self.__client1C.get(url, MethodResult.Data)

        self._validate(content)

        return content.get('data')

    async def get_invoices_statistic(self, supplier_id=None):
        url = f"{LKP_1C_URL}invoices/statistic/{supplier_id}"
        content = await self.__client1C.get(url, MethodResult.Data)

        self._validate(content)

        return content.get('data')

    async def add_register(self, body):
        url = f"{LKP_1C_URL}invoices/documents/registers"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))

        self._register_validate(content)

        data = content.get('data')
        return InvoicesRegisterStatusData(id=data.get('id'), status=data.get('status'))

    async def save_register(self, body, id=None):
        url = f"{LKP_1C_URL}invoices/documents/registers/{id}"
        content = await self.__client1C.put(url, keys_to_camelcase(body.dict()))

        self._register_validate(content)

        data = content.get('data')
        return InvoicesRegisterStatusData(id=data.get('id'), status=data.get('status'))

    async def delete_register(self, id):
        url = f"{LKP_1C_URL}invoices/documents/registers/{id}"
        content = await self.__client1C.delete(url)

        self._register_validate(content)

        return True

    async def send_register(self, id):
        url = f"{LKP_1C_URL}invoices/documents/registers/{id}/send"
        content = await self.__client1C.put(url)

        self._register_validate(content)

        data = content.get('data')
        return InvoicesRegisterStatusData(id=data.get('id'), status=data.get('status'))

    async def documents_check(self, register_id, body):
        url = f"{LKP_1C_URL}invoices/documents/registers/{register_id}/check_invoices"
        content = await self.__client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        return True
