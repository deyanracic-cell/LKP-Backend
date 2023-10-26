from core.base.schemas.core import BaseModelSchema


class PartnerTypeData(BaseModelSchema):
    """No description"""
    code: str
    name: str


class WaresGroupData(BaseModelSchema):
    """No description"""
    code: str
    name: str



class ServiceData(BaseModelSchema):
    """No description"""
    code: str
    name: str


class PartnerByInnData(BaseModelSchema):
    """No description"""
    short_name: str
    address: str
