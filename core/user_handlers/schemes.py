from typing import Optional, List

from pydantic import BaseModel

from core.auth.models import User
from core.base.schemas.odm.core import BaseModelSchemaODM
from core.base.schemas.responses import SuccessResponseData
from core.user_handlers.models import AccessGroup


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


class UserUpdateResponseSchema(SuccessResponseData):
    data: NewUserScheme


class UserResponseScheme(SuccessResponseData):
    data: List[User]


class AccessGroupScheme(BaseModelSchemaODM):
    type: str
    access_group: str

    class Meta:
        odm_class = AccessGroup


class UserAccessGroupsOperationsScheme(BaseModelSchemaODM):
    email: str
    operations: List[AccessGroupScheme]


class UserAccessGroupsOperationsResponseScheme(SuccessResponseData):
    data: List[UserAccessGroupsOperationsScheme]
