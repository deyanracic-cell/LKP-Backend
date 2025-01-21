from typing import List, Optional

from core.api.apps.comm.schemas.data import WaresGroupCommData
from core.api.apps.registration.schemas.data import PartnerTypeData, PartnerByInnData, ServiceData
from core.api.apps.auth.schemas.data import TokenData
from core.base.schemas.responses import SuccessResponseData


class PartnerTypeSuccessResponseData(SuccessResponseData):
    data: List[PartnerTypeData]


class WaresGroupSuccessResponseData(SuccessResponseData):
    data: List[WaresGroupCommData]


class ServicesSuccessResponseData(SuccessResponseData):
    data: List[ServiceData]


class PartnerByInnSuccessResponseData(SuccessResponseData):
    data: Optional[PartnerByInnData]


class RegistrationResponseData(SuccessResponseData):
    tokens: Optional[TokenData]


class Check1CInnSuccessResponseData(SuccessResponseData):
    data: dict
