from typing import List

from core.base.schemas.responses import SuccessResponseData
from core.srv.apps.banners.schemas.data import BannerData


class BannersSuccessResponseData(SuccessResponseData):
    data: List[BannerData]


class BannerSuccessResponseData(SuccessResponseData):
    data: BannerData
