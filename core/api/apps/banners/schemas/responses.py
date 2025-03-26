from typing import List

from core.api.apps.banners.schemas.data import BannerData
from core.base.schemas.responses import SuccessResponseData


class BannersSuccessResponseData(SuccessResponseData):
    data: List[BannerData]


class BannerSuccessResponseData(SuccessResponseData):
    data: BannerData
