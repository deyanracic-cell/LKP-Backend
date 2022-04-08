import datetime
from typing import List, Optional
from pydantic import Field
from core.base.schemas.odm.core import BaseModelSchemaODM


class Value(BaseModelSchemaODM):
    id: str
    value: str


class UndersupplyTableItemData(BaseModelSchemaODM):
    shop: Optional[Value] = Field(description="Магазин")
    receiptDate: Optional[str]
    supplierOrder: Optional[Value] = Field(description="Заказ поставщику")
    nomenclature: Optional[Value] = Field(description="Номенклатура")
    manufacturer: Optional[Value] = Field(description="Производитель")
    quantity: Optional[int] = Field(description="Количество")
    sum: Optional[int] = Field(description="Сумма")
    reason: Optional[Value] = Field(description="Причина недопоставки")
    manager_сomment: Optional[str] = Field(description="Комментарий менеджера", alias='managerComment')
    numberTTN: Optional[str] = Field(description="Номер ТТН")
    documentDate: Optional[str] = Field(description="Дата документа")
    barcode: Optional[str] = Field(description="Штрихкод")


class UndersupplyTableData(BaseModelSchemaODM):
    total_count: Optional[int] = Field(description="Общее количество строк в таблице недопоставок", alias='totalCount')
    orders: Optional[List[UndersupplyTableItemData]]
