from typing import List

from core.api.apps.registration.schemas.data import PartnerTypeData, PartnerByInnData
from core.base.schemas.responses import SuccessResponseData


class PartnerTypeSuccessResponseData(SuccessResponseData):
    data: List[PartnerTypeData]


class PartnerByInnSuccessResponseData(SuccessResponseData):
    data: PartnerByInnData
