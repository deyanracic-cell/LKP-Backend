from typing import List, Optional
from pydantic import Field, BaseModel
from core.base.schemas.odm.core import BaseModelSchemaODM


class Value(BaseModelSchemaODM):
    id: str | int
    value: str


class SuppliersData(BaseModelSchemaODM):
    suppliers: List[Value] = Field(alias="suppliers")
    current_supplier: Value = Field(alias="currentSupplier")


class WaresGroupCommData(BaseModelSchemaODM):
    group_id: str = Field(alias="groupId")
    group_name: str = Field(alias="groupName")
    group_code: int = Field(alias="groupCode")
    payment_deferment: Optional[int] = Field(alias="paymentDeferment")
    wares_type: str = Field(alias="waresType")
    group_type_id: int = Field(alias="groupTypeId")
    group_type_name: str = Field(alias="groupTypeName")
    mercury: bool = Field()
    segments: List[str] = Field()


class CommSerCurrentSupplierBody(BaseModel):
    id: str = Field(description="Идентификатор")
    value: Optional[str] = Field(description="Имя")
