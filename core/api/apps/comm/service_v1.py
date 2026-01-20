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
from core.srv.func.customer_helpers import get_user_customer_codes, sync_current_supplier_to_current_customer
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
        """Установка текущего поставщика для пользователя с синхронизацией Customer."""
        user = await self._user_repository.get_user_by_id(login)

        # Обновление устаревшего поля
        user.current_supplier = current_supplier

        # Синхронизация с коллекцией Customer через helper
        if current_supplier and isinstance(current_supplier, dict):
            await sync_current_supplier_to_current_customer(user, current_supplier)

        await self._user_repository.save_user(user)

    async def get_wares_groups_from_suppliers(self, supplier_id: str, user: User):
        """Получение групп товаров от поставщика с проверкой доступа через Customer."""
        user_suppliers = await get_user_customer_codes(user)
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
