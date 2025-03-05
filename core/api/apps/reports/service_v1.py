import abc
import dataclasses
import json

from core.api.apps.reports.exceptions import ReportException
from core.api.apps.reports.schemas.data import TradeTurnoverData
from core.srv.config import LKP_1C_URL
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


@dataclasses.dataclass
class AbstractReport(abc.ABC):
    __client1C: AbstractClient1c
    __client_corportal: AbstractClient1c

    @abc.abstractmethod
    async def get_trade_turnover_report(self) -> TradeTurnoverData:
        """Метод для получения данных отчета по товарообороту"""


class ReportService(AbstractReport):

    def __init__(self, client1c_container, client_corportal_container):
        self.__client1C = client1c_container.service()
        self.__client_corportal = client_corportal_container

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code >= 400:
            raise ReportException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise ReportException(*content.get("messages"))

    async def get_trade_turnover_report(self) -> TradeTurnoverData:
        url = f"{LKP_1C_URL}undersupply/reports/tradeTurnover/"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")
