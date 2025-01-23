import abc
from typing import List

from core.api.apps.banners.exceptions import BannersException
from core.api.apps.banners.models import Banner
from core.api.apps.banners.schemas.data import BannerData
from core.srv.db.mongodb import engine


class AbstractBanners(abc.ABC):

    @abc.abstractmethod
    async def get_banners(self) -> List[BannerData]:
        """Метод для получения баннеров"""

    @abc.abstractmethod
    async def get_banner(self, id: str = None) -> BannerData:
        """Метод для получения баннера"""

    @abc.abstractmethod
    async def banner_save(self, banner: Banner = None) -> BannerData:
        """Метод для сохранения баннера"""


class BannersService(AbstractBanners):

    async def get_banners(self):
        items = await engine.find(Banner, {"enabled": True}, sort=Banner.priority.asc())
        return BannerData.many_from_odm(items)

    async def get_banner(self, id=None):
        item = await engine.find_one(Banner, Banner.id == id)
        if item is None:
            raise BannersException(f"Баннер с ID {id} не определен")

    async def banner_save(self, banner=None):
        await engine.save(banner)
        return banner
