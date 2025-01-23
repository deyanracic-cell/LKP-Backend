from typing import Optional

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


class PartnerByInnData(BaseModelSchema):
    """No description"""

    short_name: Optional[str]
    address: Optional[str]
    is_supplier: Optional[bool]
