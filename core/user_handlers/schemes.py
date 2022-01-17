from typing import Optional, List

from core.auth.models import User
from core.base.schemas.odm.core import BaseModelSchemaODM
from core.base.schemas.responses import SuccessResponseData


class NewUserScheme(BaseModelSchemaODM):
    counterparty_code: int
    email: str
    password: str
    full_name: Optional[str] = None


class NewUserEmailScheme(NewUserScheme):
    transaction_type: Optional[str] = None


class Permission1C(BaseModelSchemaODM):
    code: int
    name: Optional[str] = None


class User1CRoleScheme(BaseModelSchemaODM):
    service: int
    transaction_type: str
    email: str


class NewUserSupplierResponseScheme(SuccessResponseData):
    data: List[NewUserScheme]


class UserResponseScheme(SuccessResponseData):
    data: List[User]


class NewUserScheme(BaseModelSchemaODM):
    counterparty_code: int
    email: str
    password: str
    full_name: Optional[str] = None


class UserPermissionsScheme(BaseModelSchemaODM):
    guid: str
    add_access_group: List[int]
    delete_access_group: List[int]
