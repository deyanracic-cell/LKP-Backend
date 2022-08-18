import datetime
from typing import List, Optional
from pydantic import Field
from core.base.schemas.odm.core import BaseModelSchemaODM


class Value(BaseModelSchemaODM):
    id: str
    value: str


class SuppliersData(BaseModelSchemaODM):
    suppliers: List[Value] = Field(alias="suppliers")
    current_supplier: Value = Field(alias="currentSupplier")