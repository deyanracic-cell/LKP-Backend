from typing import Dict, List, Optional

from core.api.apps.auth.schemas.data import TokenData
from core.api.apps.comm.schemas.data import WaresGroupCommData
from core.api.apps.registration.schemas.data import (
    BankInfoData,
    LegitimacyData,
    PartnerByInnData,
    PartnerTypeData,
    ServiceData,
)
from core.base.schemas.responses import SuccessResponseData


class PartnerTypeSuccessResponseData(SuccessResponseData):
    data: List[PartnerTypeData]


class WaresGroupSuccessResponseData(SuccessResponseData):
    data: List[WaresGroupCommData]


class ServicesSuccessResponseData(SuccessResponseData):
    data: List[ServiceData]


class PartnerByInnSuccessResponseData(SuccessResponseData):
    data: Optional[PartnerByInnData]


class BankInfoSuccessResponseData(SuccessResponseData):
    data: Optional[BankInfoData]


class RegistrationResponseData(SuccessResponseData):
    tokens: Optional[TokenData]


class CheckSupplierExistsResponseData(SuccessResponseData):
    """Ответ на запрос проверки существования поставщика"""

    data: Dict[str, bool]


class LegitimacySuccessResponseData(SuccessResponseData):
    """Успешный ответ со списком данных легитимности"""

    data: List[LegitimacyData]
