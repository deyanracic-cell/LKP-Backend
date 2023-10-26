from typing import List

from core.api.apps.registration.schemas.data import PartnerTypeData, PartnerByInnData, WaresGroupData, ServiceData
from core.base.schemas.responses import SuccessResponseData


class PartnerTypeSuccessResponseData(SuccessResponseData):
    data: List[PartnerTypeData]


class WaresGroupSuccessResponseData(SuccessResponseData):
    data: List[WaresGroupData]


class ServicesSuccessResponseData(SuccessResponseData):
    data: List[ServiceData]


class PartnerByInnSuccessResponseData(SuccessResponseData):
    data: PartnerByInnData
