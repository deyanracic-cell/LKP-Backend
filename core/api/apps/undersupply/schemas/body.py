from typing import Union
from pydantic import BaseModel, Field


class UndersupplySetStatus(BaseModel):
    feature: str = Field(description="Признак", alias="feature")
    order_number: str = Field(description="Номер заказа", alias="orderNumber")
    order_date: str = Field(description="Дата заказа", alias="orderDate")
    store_code: str = Field(description="Код магазина", alias="storeCode")
    product_code: int | str = Field(description="Код товара", alias="productCode")
    order_status: str = Field(description="Статус заказа", alias="orderStatus")
    current_order_status: str = Field(description="Статус заказа", alias="currentOrderStatus")
    reason_code: int = Field(description="Причина", alias="reasonCode")
    comment: str = Field(description="Комментарий", alias="comment")
    period_end: str = Field(description="Комментарий", alias="periodEnd")
    period_start: str = Field(description="Комментарий", alias="periodStart")
    receipt_date: str = Field(description="Комментарий", alias="receiptDate")
    supplier_code: str = Field(description="Комментарий", alias="supplierCode")


class UndersupplyUploadFromExcel(BaseModel):
    is_supplier: bool = Field(description="Поставщик", alias="isSupplier")
    data: str = Field(description="Данные", alias="data")


class PenaltyRegistryConfirm(BaseModel):
    supplier_code: str = Field(description="Код поставщика", alias="supplierCode")
    date: str = Field(description="Дата", alias="date")
    segment_code: int = Field(description="Код сегмента", alias="segmentCode")
    user_uuid: str = Field(description="UUID пользователя", alias="userUuid")
    is_promo: bool = Field(description="Признак промо", alias="isPromo")
    producer: Union[str, int]  = Field(description="Код производителя", alias="producerCode")
    store_format: str = Field(description="Идентификатор формата", alias="formatId")


class PenaltyRegistrySave(BaseModel):
    supplier: str = Field(description="Код поставщика", alias="supplier")
    date: str = Field(description="Дата", alias="date")
    segment: int = Field(description="Код сегмента", alias="segment")
    supplier_solution: str = Field(description="Решение поставщика", alias="supplierSolution")
    user_uuid: str = Field(description="UUID пользователя", alias="userUuid")
    is_promo: bool = Field(description="Признак промо", alias="isPromo")
    producer: Union[str, int] = Field(description="Код производителя", alias="producerCode")
    store_format: str = Field(description="Идентификатор формата", alias="formatId")
