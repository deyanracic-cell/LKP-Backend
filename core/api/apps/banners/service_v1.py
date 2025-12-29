import abc
import dataclasses
import json
from typing import Any, Dict, List

from loguru import logger

from core.api.apps.auth.models import User
from core.api.apps.banners.exceptions import BannersException, ReportException
from core.api.apps.banners.models import Banner
from core.api.apps.banners.schemas.data import BannerData
from core.srv.db.mongodb import engine
from core.srv.services.protocols import Client1cProtocol


class AbstractBanners(abc.ABC):

    @abc.abstractmethod
    async def get_banners(self, user: User = None) -> List[BannerData]:
        """Метод для получения баннеров"""

    @abc.abstractmethod
    async def get_banner(self, id: str = None) -> BannerData:
        """Метод для получения баннера"""

    @abc.abstractmethod
    async def banner_save(self, banner: Banner = None) -> BannerData:
        """Метод для сохранения баннера"""


class BannersService(AbstractBanners):

    async def get_banners(self, user: User = None):
        query = {
            "enabled": True,
            "$or": [
                {"roles": {"$exists": False}},
                {"roles": {"$size": 0}},
                {"roles": {"$in": user.roles if user else []}},
            ],
        }
        items = await engine.find(Banner, query, sort=Banner.priority.asc())
        return BannerData.many_from_odm(items)

    async def get_banner(self, id=None):
        item = await engine.find_one(Banner, Banner.id == id)
        if item is None:
            raise BannersException(f"Баннер с ID {id} не определен")

    async def banner_save(self, banner=None):
        await engine.save(banner)
        return banner


@dataclasses.dataclass
class AbstractReport(abc.ABC):
    _client1c: Client1cProtocol

    @abc.abstractmethod
    async def get_trade_turnover_report(
        self, supplier_id: str, date_start: str, date_end: str
    ) -> Dict[str, Any]:
        """Метод для получения данных отчета по товарообороту"""


@dataclasses.dataclass
class ReportService(AbstractReport):
    _client1c: Client1cProtocol

    @staticmethod
    def _validate(content):
        if not content:
            raise ReportException("При получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code >= 400:
            messages = json.loads(content.body).get("messages", dict())
            raise ReportException(*messages)

        if content.get("error"):
            raise ReportException(*content.get("messages"))

    async def get_trade_turnover_report(
        self, supplier_id: str, date_start: str, date_end: str
    ) -> Dict[str, Any]:
        if not all([supplier_id, date_start, date_end]):
            raise ReportException("Отсутствуют обязательные параметры")

        # FIXME-BANNERS-001: Этот endpoint из секции undersupply/
        # Следует перенести в модуль undersupply или использовать отдельный UndersupplyProtocol
        # когда модуль undersupply будет отрефакторен
        endpoint = f"undersupply/reports/trade/turnover/{supplier_id}/{date_start}/{date_end}"
        logger.info(f"Запрос отчета о товарообороте: {endpoint}")

        content = await self._client1c.get_endpoint(endpoint)
        self._validate(content)
        return content.get("data")
