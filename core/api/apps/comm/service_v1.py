import abc
import dataclasses
import json
from typing import List

from core.api.apps.auth.models import User
from core.api.apps.comm.exceptions import CommException
from core.api.apps.comm.schemas.data import SuppliersData, Value, WaresGroupCommData
from core.api.apps.scheduledelivery.schemas.data import StoresData, WaresGroupData
from core.base.data import ObjectData
from core.srv.db.repositories.users import UserMongoRepository
from core.srv.func.customer_helpers import get_user_customer_codes, sync_current_supplier_to_current_customer
from core.srv.services.protocols import Client1cProtocol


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
    _client1C: Client1cProtocol
    _user_repository: UserMongoRepository

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code == 400:
            raise CommException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise CommException(*content.get("messages"))

    async def get_user_segments(self, user_id=None):
        content = await self._client1C.get_user_segments(user_id)
        self._validate(content)
        return content.get("data")

    async def get_user_suppliers(self, user_id=None):
        content = await self._client1C.get_user_suppliers(user_id)
        self._validate(content)
        return content.get("data")

    async def get_stores(self):
        content = await self._client1C.get_stores()
        self._validate(content)
        return content.get("data")

    async def get_segments(self):
        content = await self._client1C.get_segments()
        self._validate(content)
        return content.get("data")

    async def get_wares_groups(self):
        content = await self._client1C.get_wares_groups()
        self._validate(content)
        return content.get("data")

    async def get_available_stores(self, supplier_id=None) -> List[StoresData]:
        content = await self._client1C.get_available_stores(supplier_id)
        self._validate(content)
        return content.get("data")

    async def get_available_waresgroups(self, supplier_id=None):
        content = await self._client1C.get_available_segments(supplier_id)
        self._validate(content)
        return content.get("data")

    async def get_available_producers(self, supplier_id=None):
        content = await self._client1C.get_available_producers(supplier_id)
        self._validate(content)
        return content.get("data")

    async def get_available_temp_modes(self, supplier_id=None):
        # FIXME-COMM-001: Этот endpoint НЕ в секции core/, а в scheduleDelivery/
        # Следует отрефакторить для использования отдельного ScheduleDeliveryProtocol или перенести в правильный сервис
        content = await self._client1C.get_endpoint(f"scheduleDelivery/supplier/availableTempModes/{supplier_id}")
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

        try:
            content = await self._client1C.get_supplier_wares_groups(supplier_id)
            if content["error"] != 0:
                raise Exception(f"Ошибка на стороне 1с: {content['messages']}")
        except Exception as e:
            raise Exception(f"Недоступен сервер 1с: {e.args}")

        return content.get("data")
