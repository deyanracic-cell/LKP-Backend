from typing import Any, Dict, Optional

from core.base.schemas.core import BaseModelSchema


class PartnerTypeData(BaseModelSchema):
    """No description"""

    code: str
    name: str


class ServiceData(BaseModelSchema):
    """No description"""

    code: str
    title: str
    description: str
    code_1c: Optional[str] = ""


class PartnerByInnData(BaseModelSchema):
    """No description"""

    short_name: Optional[str]
    address: Optional[str]
    is_supplier: Optional[bool]


class BankInfoData(BaseModelSchema):
    """Данные о банке, полученные через API DaData"""

    data: Optional[Dict[str, Any]]


class LegitimacyData(BaseModelSchema):
    """Данные легитимности для фронтенда"""

    id: str
    name: str
    html: str
    priority: int
