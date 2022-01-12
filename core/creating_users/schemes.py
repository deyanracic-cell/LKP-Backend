from typing import Optional


from core.base.schemas.odm.core import BaseModelSchemaODM


class NewUserSupplierScheme(BaseModelSchemaODM):
    counterparty_code: int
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
