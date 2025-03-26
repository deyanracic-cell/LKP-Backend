from typing import List, Optional

from pydantic import BaseModel, Field

from core.base.schemas.odm.core import BaseModelSchemaODM


class Value(BaseModelSchemaODM):
    id: str | int
    value: str


class SuppliersData(BaseModelSchemaODM):
    suppliers: List[Value] = Field(alias="suppliers")
    current_supplier: Value = Field(alias="currentSupplier")


class WaresGroupCommData(BaseModelSchemaODM):
    group_id: Optional[str] = Field(alias="groupId")
    group_name: str = Field(alias="groupName")
    group_code: Optional[int] = Field(alias="groupCode")
    payment_deferment: Optional[int] = Field(None, alias="paymentDeferment")
    wares_type: Optional[str] = Field(None, alias="waresType")
    group_type_id: Optional[int] = Field(None, alias="groupTypeId")
    group_type_name: Optional[str] = Field(None, alias="groupTypeName")
    mercury: Optional[bool] = Field(None)
    segments: List[str] = Field()


class CommSerCurrentSupplierBody(BaseModel):
    id: str = Field(description="Идентификатор")
    value: Optional[str] = Field(description="Имя")
