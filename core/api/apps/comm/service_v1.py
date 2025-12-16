import abc
import dataclasses
import json
from typing import List

from core.api.apps.auth.models import User
from core.api.apps.comm.exceptions import CommException
from core.api.apps.comm.schemas.data import SuppliersData, Value, WaresGroupCommData
from core.api.apps.scheduledelivery.schemas.data import StoresData, WaresGroupData
from core.base.data import ObjectData
from core.srv.config import LKP_1C_URL
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


class AbstractComm(abc.ABC):
    @abc.abstractmethod
    async def get_user_segments(self, user_id: str | None = None) -> List[str]:
        """Метод для получения сегментам из 1С"""

    @abc.abstractmethod
    async def get_user_suppliers(self, user_id: str = None) -> SuppliersData:
        """Метод для получения контрагентов"""

    @abc.abstractmethod
    async def get_stores(self) -> List[Value]:
        """Метод для получения магазинов"""

    @abc.abstractmethod
    async def get_segments(self) -> List[Value]:
        """Метод для получения сегментам из 1С"""

    @abc.abstractmethod
    async def get_wares_groups(self) -> List[WaresGroupCommData]:
        """Метод для получения групп товаров из 1С"""

    @abc.abstractmethod
    async def get_available_stores(self, supplier_id: str | None = None) -> List[StoresData]:
        """Метод для получения формат магазинов, список магазинов доступные поставщику"""

    @abc.abstractmethod
    async def get_available_waresgroups(self, supplier_id: str | None = None) -> List[WaresGroupData]:
        """Метод для получения список товарных групп, доступных поставщику"""

    @abc.abstractmethod
    async def get_available_producers(self, supplier_id: str | None = None) -> List[ObjectData]:
        """Метод для получения список производителей, доступных поставщику"""

    @abc.abstractmethod
    async def get_available_temp_modes(self, supplier_id: str | None = None) -> List[ObjectData]:
        """Метод для получения список температурных режимов, доступных поставщику"""

    @abc.abstractmethod
    async def set_current_supplier(self, id_: str, current_supplier):
        """Установить текущего поставщика"""


@dataclasses.dataclass
class CommService(AbstractComm):
    _client1C: AbstractClient1c
    _user_repository: UserMongoRepository
    # def __init__(self, client1c_container):
    #     self._client1C = client1c_container.service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code == 400:
            raise CommException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise CommException(*content.get("messages"))

    async def get_user_segments(self, user_id=None):
        url = f"{LKP_1C_URL}core/user/segments/{user_id}"
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_user_suppliers(self, user_id=None):
        url = f"{LKP_1C_URL}core/user/suppliers/{user_id}"
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_stores(self):
        url = f"{LKP_1C_URL}core/stores"
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_segments(self):
        url = f"{LKP_1C_URL}core/segments"
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_wares_groups(self):
        url = f"{LKP_1C_URL}core/wares_groups"
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_available_stores(self, supplier_id=None) -> List[StoresData]:
        url = f"{LKP_1C_URL}core/supplier/availableStores/{supplier_id}"
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_available_waresgroups(self, supplier_id=None):
        url = f"{LKP_1C_URL}core/supplier/availableSegments/{supplier_id}"
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_available_producers(self, supplier_id=None):
        url = f"{LKP_1C_URL}core/supplier/availableProducers/{supplier_id}"
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_available_temp_modes(self, supplier_id=None):
        url = f"{LKP_1C_URL}scheduleDelivery/supplier/availableTempModes/{supplier_id}"
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def set_current_supplier(self, login: str, current_supplier):
        """
        Установка текущего поставщика пользователю.

        Обновляет как legacy-поле current_supplier, так и нормализованное current_customer.

        Parameters
        ----------
        login : str
            Логин пользователя
        current_supplier : dict
            Данные поставщика (словарь с id и value)
        """
        from core.api.apps.customer.models import Customer
        from core.srv.db.mongodb import engine as db_engine

        user = await self._user_repository.get_user_by_id(login)
        user.current_supplier = current_supplier

        # Синхронизация с нормализованным полем current_customer
        if current_supplier and isinstance(current_supplier, dict):
            supplier_code = current_supplier.get("id") or current_supplier.get("supplier_code")
            if supplier_code:
                supplier_code = str(supplier_code)
                customer = await db_engine.find_one(Customer, Customer.code == supplier_code)
                if customer:
                    user.current_customer = customer.id
                else:
                    # Если контрагент не найден, создаем его
                    name = current_supplier.get("value") or current_supplier.get("name") or "Неизвестно"
                    new_customer = Customer(code=supplier_code, name=name)
                    await db_engine.save(new_customer)
                    user.current_customer = new_customer.id

        await self._user_repository.save_user(user)

    async def get_wares_groups_from_suppliers(self, supplier_id: str, user: User):
        user_suppliers = [supplier["id"] for supplier in user.suppliers]
        if supplier_id not in user_suppliers:
            raise Exception("Указан недоступный контрагент")

        url = f"{LKP_1C_URL}/core/supplier/{supplier_id}/wares_groups"
        try:
            content = await self._client1C.get(url, MethodResult.Data)
            if content["error"] != 0:
                raise Exception(f"Ошибка на стороне 1с: {content['messages']}")
        except Exception as e:
            raise Exception(f"Недоступен сервер 1с: {e.args}")

        return content.get("data")
