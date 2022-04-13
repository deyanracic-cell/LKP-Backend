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


class UndersupplyActualServiceLevelItem(BaseModelSchemaODM):
    shop: Optional[str] = Field(description="Магазин")
    item: Optional[str] = Field(description="Номенклатура")
    quantity_ordered: Optional[int] = Field(description="Количество заказано", alias='quantityOrdered')
    sum_ordered: Optional[float] = Field(description="Сумма заказано", alias='sumOrdered')
    quantity_brought: Optional[int] = Field(description="Количество привезено", alias='quantityBrought')
    sum_brought: Optional[float] = Field(description="Сумма заказано", alias='sumBrought')
    quantity_underdelivery: Optional[int] = Field(description="Количество недопоставлено", alias='quantityUnderdelivery')
    sum_underdelivery: Optional[float] = Field(description="Сумма недопоставлено", alias='sumUnderdelivery')
    segment: Optional[str] = Field(description="Сегмент")
    category: Optional[str] = Field(description="Категория номенклатуры")
    family: Optional[str] = Field(description="Семья номенклатуры")
    itemCode: Optional[str] = Field(description="Код номенклатуры")
    vendor_code: Optional[str] = Field(description="Код поставщика", alias='vendorCode')
    manufacturer: Optional[str] = Field(description="Производитель")
    order_number: Optional[str] = Field(description="Номер заказа", alias='orderNumber')
    order_date: Optional[datetime.datetime] = Field(description="Дата заказа", alias='orderDate')
    receipt_date: Optional[datetime.datetime] = Field(description="Дата оплаты", alias='receiptDate')
    document_date: Optional[str] = Field(description="Дата документа", alias='documentDate')
    number_TTN: Optional[str] = Field(description="Номер ТТН", alias='numberTTN')
    city: Optional[str] = Field(description="Город")
    format: Optional[str] = Field(description="Формат")
    promo_type: Optional[str] = Field(description="Вид промо", alias='promoType')
    promo_start_date: Optional[datetime.datetime] = Field(description="Дата начала промо", alias='promoStartDate')
    promo_end_date: Optional[datetime.datetime] = Field(description="Дата окончания промо", alias='promoEndDate')
    promo_start_date_purchase: Optional[datetime.datetime] = Field(description="Дата начала закупки на промо",
                                                                   alias='promoStartDatePurchase')
    promo_end_date_purchase: Optional[datetime.datetime] = Field(description="Дата окончания закупки на промо",
                                                                 alias='promoEndDatePurchase')


class UndersupplyTableData(BaseModelSchemaODM):
    total_count: Optional[int] = Field(description="Общее количество строк в таблице недопоставок", alias='totalCount')
    orders: Optional[List[UndersupplyTableItemData]]
