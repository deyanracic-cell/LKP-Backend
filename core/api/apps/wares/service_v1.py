import abc
import json
from typing import List

from core.api.apps.wares.exceptions import WaresException
from core.api.apps.wares.schemas.data import ApplicationsData, Value
from core.srv.config import LKP_1C_URL
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


class AbstractWares(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_applications(
        self,
        supplier_id: str,
        wares_group: str = None,
        author_me: bool = None,
        date_from: str = None,
        date_to: str = None,
    ) -> List[ApplicationsData]:
        """Метод для получения списка заявок на формирование номенклатуры"""

    @abc.abstractmethod
    async def get_wares_groups(self, supplier_id: str) -> List[Value]:
        """Метод для получения списка заявок на формирование номенклатуры"""


class WaresService(AbstractWares):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _add_parameter(name: str, value, params):
        if value:
            params[name] = value
        return params

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code == 400:
            raise WaresException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise WaresException(*content.get("messages"))

    async def get_applications(self, supplier_id, wares_group=None, author_me=None, date_from=None, date_to=None):
        params = {}
        params = self._add_parameter("waresGroup", wares_group, params)
        params = self._add_parameter("dateFrom", date_from, params)
        params = self._add_parameter("dateTo", date_to, params)
        params["authorMe"] = int(author_me)
        url = f"{LKP_1C_URL}wares/applications/{supplier_id}/"
        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get("data")

    async def get_wares_groups(self, supplier_id):
        url = f"{LKP_1C_URL}wares/waresGroups/{supplier_id}/"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")
