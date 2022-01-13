from typing import Optional, List

from core.auth.models import User
from core.base.schemas.odm.core import BaseModelSchemaODM
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData


class NewUserSupplierScheme(BaseModelSchemaODM):
    counterparty_code: int  # adsasd
    email: str
    password: str
    full_name: Optional[str] = None
    transaction_type: Optional[str] = None


class Permission1C(BaseModelSchemaODM):
    code: int
    name: Optional[str] = None


class User1CRoleScheme(BaseModelSchemaODM):
    service: int
    transaction_type: str
    email: str


class NewUserSupplierResponseScheme(SuccessResponseData):
    data: List[NewUserSupplierScheme]


class UserResponseScheme(SuccessResponseData):
    data: List[User]
