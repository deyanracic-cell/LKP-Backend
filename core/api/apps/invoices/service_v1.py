import abc
import datetime
import json
from typing import Optional

from core.api.apps.invoices.exceptions import (
    InvoicesException,
    RegisterWithoutIdException,
    RegisterWithoutStatusException,
)
from core.api.apps.invoices.schemas.body import DocumentsCheckBody
from core.api.apps.invoices.schemas.data import (
    InvoiceData,
    InvoicesFiltersData,
    InvoicesRegisterData,
    InvoicesRegisterStatusData,
    InvoicesStatisticData,
)
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client1c_lkp_api import Client1cInvoicesService


class AbstractInvoice(abc.ABC):
    _client1c_invoices: Client1cInvoicesService

    @abc.abstractmethod
    async def get_filters(
        self,
        supplier_id: str = None,
        date_from: Optional[datetime.date] = None,
        date_to: Optional[datetime.date] = None,
        with_errors: Optional[bool] = True,
        params: Optional[dict] = None,
    ) -> InvoicesFiltersData:
        """Метод для получения списков доступных значений фильтров"""

    @abc.abstractmethod
    async def get_invoices(
        self,
        supplier_id: str = None,
        date_from: Optional[datetime.date] = None,
        date_to: Optional[datetime.date] = None,
        with_errors: Optional[bool] = True,
        params: Optional[dict] = None,
    ) -> [InvoiceData]:
        """Метод для получения списка накладных"""

    @abc.abstractmethod
    async def get_invoices_excel(
        self,
        supplier_id: str = None,
        date_from: Optional[datetime.date] = None,
        date_to: Optional[datetime.date] = None,
        with_errors: Optional[bool] = True,
        params: Optional[dict] = None,
    ) -> str:
        """Метод для получения отчета excel по накладным"""

    @abc.abstractmethod
    async def get_invoice_excel(self, invoice_id: str) -> str:
        """Метод для получения счет фактуры excel по накладной"""

    @abc.abstractmethod
    async def get_invoice(self, id: str = None) -> InvoiceData:
        """Метод для получения данных накладной"""


class InvoiceService(AbstractInvoice):

    def __init__(self, client1c_container):
        self._client1c_invoices = client1c_container.service()

    @staticmethod
    def _validate(content):
        if isinstance(content, bytes):
            return

        if not content:
            raise Exception("при получении с-ф произошла ошибка")

        if not isinstance(content, dict) and content.status_code == 400:
            raise InvoicesException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise InvoicesException(*content.get("messages"))

        data = content.get("data")

        if data is None:
            raise InvoicesException("при получении с-ф произошла ошибка")

    async def get_filters(
        self, supplier_id=None, date_from=None, date_to=None, with_errors=True, params: Optional[dict] = None
    ):
        content = await self._client1c_invoices.get_filters(supplier_id, date_from, date_to, with_errors, params)
        self._validate(content)
        return content.get("data")

    async def get_invoices(
        self, supplier_id=None, date_from=None, date_to=None, with_errors=True, params: Optional[dict] = None
    ):
        content = await self._client1c_invoices.get_invoices(supplier_id, date_from, date_to, with_errors, params)
        self._validate(content)
        return content.get("data")

    async def get_invoices_excel(
        self, supplier_id=None, date_from=None, date_to=None, with_errors=True, params: Optional[dict] = None
    ):
        content = await self._client1c_invoices.get_invoices_excel(
            supplier_id, date_from, date_to, with_errors, params
        )
        self._validate(content)
        return content.get("data")

    async def get_invoice_excel(self, invoice_id):
        content = await self._client1c_invoices.get_invoice_excel(invoice_id)
        self._validate(content)
        return content

    async def get_invoice(self, id=None):
        content = await self._client1c_invoices.get_invoice(id)
        self._validate(content)
        return content.get("data")


class AbstractRegister(abc.ABC):
    _client1c_invoices: Client1cInvoicesService

    @abc.abstractmethod
    async def get_invoices_registers(
        self,
        supplier_id: str = None,
        date_from: Optional[datetime.date] = None,
        date_to: Optional[datetime.date] = None,
    ) -> [InvoicesRegisterData]:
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
            raise InvoicesException("при получении реестров с-ф произошла ошибка")

        if not isinstance(content, dict) and content.status_code == 400:
            raise InvoicesException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise InvoicesException(*content.get("messages"))

        data = content.get("data")

        if data is None:
            raise InvoicesException("при получении реестров с-ф произошла ошибка")

    @staticmethod
    def _register_validate(content):
        if not content:
            raise InvoicesException("при получении реестров с-ф произошла ошибка")

        if content.get("error"):
            raise InvoicesException(*content.get("messages"))

        data = content.get("data")

        if data is None:
            raise InvoicesException("при получении реестра накладных произошла ошибка")

        if data.get("id") is None:
            raise RegisterWithoutIdException
        if data.get("status") is None:
            raise RegisterWithoutStatusException

    def __init__(self, client1c_container):
        self._client1c_invoices = client1c_container.service()

    async def get_invoices_registers(self, supplier_id=None, date_from=None, date_to=None):
        content = await self._client1c_invoices.get_registers(supplier_id, date_from, date_to)
        self._validate(content)
        return content.get("data")

    async def get_invoices_register(self, id=None):
        content = await self._client1c_invoices.get_register(id)
        self._validate(content)
        return content.get("data")

    async def get_invoices_statistic(self, supplier_id=None):
        content = await self._client1c_invoices.get_statistic(supplier_id)
        self._validate(content)
        return content.get("data")

    async def add_register(self, body):
        content = await self._client1c_invoices.add_register(keys_to_camelcase(body.dict()))
        self._register_validate(content)
        data = content.get("data")
        return InvoicesRegisterStatusData(id=data.get("id"), status=data.get("status"))

    async def save_register(self, body, id=None):
        content = await self._client1c_invoices.save_register(id, keys_to_camelcase(body.dict()))
        self._register_validate(content)
        data = content.get("data")
        return InvoicesRegisterStatusData(id=data.get("id"), status=data.get("status"))

    async def delete_register(self, id):
        content = await self._client1c_invoices.delete_register(id)
        self._register_validate(content)
        return True

    async def send_register(self, id):
        content = await self._client1c_invoices.send_register(id)
        self._register_validate(content)
        data = content.get("data")
        return InvoicesRegisterStatusData(id=data.get("id"), status=data.get("status"))

    async def documents_check(self, register_id, body):
        content = await self._client1c_invoices.check_documents(register_id, keys_to_camelcase(body.dict()))
        self._validate(content)
        return True
