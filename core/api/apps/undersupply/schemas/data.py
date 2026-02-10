import datetime
from typing import List, Optional

from pydantic import Field, field_validator

from core.base.schemas.odm.core import BaseModelSchemaODM


class Value(BaseModelSchemaODM):
    id: str | int
    value: str


class UndersupplyTableItemData(BaseModelSchemaODM):
    store: Optional[Value] = Field(description="Магазин")
    receipt_date: Optional[str] = Field(description="Дата", alias="receiptDate")
    supplier_order: Optional[Value] = Field(description="Заказ поставщику", alias="supplierOrder")
    nomenclature: Optional[Value] = Field(description="Номенклатура")
    producer: Optional[Value] = Field(description="Производитель")
    quantity: Optional[float] = Field(description="Количество")
    sum: Optional[float] = Field(description="Сумма")
    reason: Optional[Value] = Field(description="Причина недопоставки")
    manager_comment: Optional[str] = Field(description="Комментарий менеджера", alias="managerComment")
    number_ttn: Optional[str] = Field(description="Номер ТТН", alias="numberTtn")
    document_date: Optional[str] = Field(description="Дата документа", alias="documentDate")
    barcode: Optional[str] = Field(description="Штрихкод")


class UndersupplyActualServiceLevelItem(BaseModelSchemaODM):
    store: Optional[str] = Field(description="Магазин")
    item: Optional[str] = Field(description="Номенклатура")

    manager_comment: Optional[str] = Field(description="Коммент менеджера", alias="managerComment")  # новое поле
    supplier_comment: Optional[str] = Field(
        default="", description="Комменатрий поставщика", alias="supplierComment"
    )  # новое поле

    supplier_solution: Optional[str] = Field(
        default=None, description="Решение поставщика", alias="supplierSolution"
    )  # новое поле
    manager_solution: Optional[str] = Field(
        default=None, description="Решение менеджера", alias="managerSolution"
    )  # новое поле

    quantity_ordered: Optional[float] = Field(description="Количество заказано", alias="quantityOrdered")
    sum_ordered: Optional[float] = Field(description="Сумма заказано", alias="sumOrdered")
    quantity_brought: Optional[float] = Field(description="Количество привезено", alias="quantityBrought")
    sum_brought: Optional[float] = Field(description="Сумма заказано", alias="sumBrought")
    quantity_underdelivery: Optional[float] = Field(
        description="Количество недопоставлено", alias="quantityUnderdelivery"
    )
    sum_underdelivery: Optional[float] = Field(description="Сумма недопоставлено", alias="sumUnderdelivery")

    segment: Optional[str] = Field(description="Сегмент")
    category: Optional[str] = Field(description="Категория номенклатуры")
    family: Optional[str] = Field(description="Семья номенклатуры")
    item_code: Optional[int] = Field(description="Код номенклатуры", alias="itemCode")
    vendor_code: Optional[str] = Field(default=None, description="Код поставщика", alias="vendoreCode")
    producer: Optional[str] = Field(description="Производитель")
    order_number: Optional[str] = Field(description="Номер заказа", alias="orderNumber")

    order_date: Optional[datetime.datetime] = Field(description="Дата заказа", alias="orderDate")
    receipt_date: Optional[datetime.datetime] = Field(description="Дата поступления план", alias="receiptDate")
    document_date: Optional[str] = Field(description="Дата поступления факт", alias="documentDate")

    number_TTN: Optional[str] = Field(description="Номер ТТН", alias="numberTtn")
    city: Optional[str] = Field(description="Город")
    format: Optional[str] = Field(description="Формат")

    promo_type: Optional[str] = Field(description="Вид промо", alias="promoType")
    promo_start_date: Optional[datetime.datetime] = Field(description="Дата начала промо", alias="promoStartDate")
    promo_end_date: Optional[datetime.datetime] = Field(description="Дата окончания промо", alias="promoEndDate")
    promo_start_date_purchase: Optional[datetime.datetime] = Field(
        description="Дата начала закупки на промо", alias="promoStartDatePurchase"
    )
    promo_end_date_purchase: Optional[datetime.datetime] = Field(
        description="Дата окончания закупки на промо", alias="promoEndDatePurchase"
    )

    provider_underdelivery_quantity: Optional[float] = Field(
        description="Недопоставка по вине поставщика, кол-во", alias="providerUnderdeliveryQuantity"
    )
    provider_underdelivery_sum: Optional[float] = Field(
        description="Недопоставка по вине поставщика, руб", alias="providerUnderdeliverySum"
    )
    customer_underdelivery_quantity: Optional[float] = Field(
        description="Недопоставка по вине заказчика, кол-во", alias="customerUnderdeliveryQuantity"
    )
    customer_underdelivery_sum: Optional[float] = Field(
        description="Недопоставка по вине заказчика, руб", alias="customerUnderdeliverySum"
    )

    manager_reason_underdelivery: Optional[str] = Field(
        default=None, description="Причина недопоставки ", alias="managerReasonUnderdelivery"
    )  # переименовал поле
    supplier_reason_underdelivery: Optional[str] = Field(
        default=None, description="Причина недопоставки", alias="supplierReasonUnderdelivery"
    )  # новое поле
    reason_underdelivery: Optional[str] = Field(description="Причина недопоставки ", alias="reasonUnderdelivery")

    service_level_quantity: Optional[float] = Field(description="Уровень сервиса, кол-во", alias="serviceLevelQuantity")
    service_level_sum: Optional[float] = Field(description="Уровень сервиса, сумма", alias="serviceLevelSum")
    production_good: Optional[bool] = Field(default=None, description="Качество", alias="productionGood")


class UndersupplyTableData(BaseModelSchemaODM):
    total_count: Optional[int] = Field(description="Общее количество строк в таблице недопоставок", alias="totalCount")
    orders: Optional[List[UndersupplyTableItemData]]


class PenaltyInfo(BaseModelSchemaODM):
    reporting_date: Optional[str] = Field(description="дата", alias="reportingDate")
    undersupply_amount: Optional[str] = Field(description="Недопоставка товара на сумму", alias="undersupplyAmount")
    fine_amount: Optional[str] = Field(description="Штраф за недопоставку товара", alias="fineAmount")
    pure_service_level: Optional[str] = Field(description="Уровень сервиса чистый", alias="pureServiceLevel")


class PenaltyRegistry(BaseModelSchemaODM):
    supplier: Optional[Value] = Field(description="Поставщик")
    date: Optional[str] = Field(description="Дата заказа")
    segment: Optional[Value] = Field(description="Сегмент")
    manager_solution: Optional[Value] = Field(description="Статус", alias="managerSolution")
    amount_to_pay: Optional[float] = Field(description="К оплате", alias="amountToPay")
    comment: Optional[str] = Field(description="Комментарий")
    supplier_solution: Optional[Value] = Field(description="Решение поставщика", alias="supplierSolution")
    undersupply_quantity: Optional[float] = Field(description="Недопоставка кол-во", alias="undersupplyQuantity")
    undersupply_sum: Optional[float] = Field(description="Недопоставка сумма", alias="undersupplySum")
    penalty_amount: Optional[float] = Field(description="Штраф", alias="penaltyAmount")
    penalty_percentage: Optional[float] = Field(description="Штраф , %", alias="penaltyPercentage")
    pure_service_level: Optional[str] = Field(description="Уровень сервиса чистый", alias="pureServiceLevel")
    is_available: Optional[bool] = Field(description="Доступен для решения", alias="isAvailable")
    attachments: Optional[bool] = Field(description="Есть документы-основания для скачивания", alias="attachments")
    is_promo: Optional[bool] = Field(description="Признак промо", alias="isPromo")
    producer: Optional[Value] = Field(description="Производитель", alias="producer")
    store_format: Optional[Value] = Field(description="Формат", alias="storeFormat")

    @field_validator("pure_service_level", mode="before")
    def parse_date_from(cls, value):
        return str(value)


class UndersupplyParams(BaseModelSchemaODM):
    quantity_of_goods: Optional[int] = Field(description="всех товаров текущего заказа", alias="quantityOfGoods")
    quantity_of_stores: Optional[int] = Field(description="всех магазинов на дату заказа", alias="quantityOfStores")
    quantity_of_documents: Optional[int] = Field(
        description="текущего товара во всех заказах", alias="quantityOfDocuments"
    )


class AttachmentsRegistrySuccessData(BaseModelSchemaODM):
    name: Optional[str] = Field(description="Наименование документа", alias="name")
    extension: Optional[str] = Field(description="Расширение", alias="extension")
    base64: Optional[str] = Field(description="Вложение", alias="base64")
