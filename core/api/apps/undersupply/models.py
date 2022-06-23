import enum
import datetime
from typing import List, Optional
from odmantic import Field, Model


class OrderStatuses(enum.StrEnum):
    WAITING_INVOICE = 'ОжидаетсяПриход'
    UNDERDELIVERY = 'Недопоставка'
    INVESTIGATION = 'Расследование'
    UNDERDELIVERY_NOT_CONFIRMED = 'НедопоставкаНеПодтверждена'
    UNDERDELIVERY_CONFIRMED_BY_MANAGER = 'НедопоставкаПодтвержденаМенеджером'
    UNDERDELIVERY_CONFIRMED_BY_SUPPLIER = 'НедопоставкаПодтвержденаПоставщиком'
    UNDERDELIVERY_NOT_BY_SUPPLIER_ERROR = 'НедопоставкаНеПоВинеПоставщика'
    CLOSED = 'Закрыт'


class OrderHistory(Model):
    """
    Модель 'История Заказов'
    """

    store: Optional[str] = Field(description="Магазин")
    item: Optional[str] = Field(description="Номенклатура")
    quantity_ordered: Optional[int] = Field(description="Количество заказано", alias="quantityOrdered")
    sum_ordered: Optional[float] = Field(description="Сумма заказано", alias="sumOrdered")
    quantity_brought: Optional[int] = Field(description="Количество привезено", alias="quantityBrought")
    sum_brought: Optional[float] = Field(description="Сумма заказано", alias="sumBrought")
    quantity_underdelivery: Optional[int] = Field(description="Количество недопоставлено",
                                                  alias="quantityUnderdelivery")
    sum_underdelivery: Optional[float] = Field(description="Сумма недопоставлено", alias="sumUnderdelivery")
    segment: Optional[str] = Field(description="Сегмент")
    category: Optional[str] = Field(description="Категория номенклатуры")
    family: Optional[str] = Field(description="Семья номенклатуры")
    item_code: Optional[str] = Field(description="Код номенклатуры", alias="itemCode")
    supplier_code: Optional[str] = Field(description="Код поставщика", alias="supplierCode")
    producer: Optional[str] = Field(description="Производитель")
    order_number: Optional[str] = Field(description="Номер заказа", alias="orderNumber")
    order_date: Optional[datetime.datetime] = Field(description="Дата заказа", alias="orderDate")
    receipt_date: Optional[datetime.datetime] = Field(description="Дата оплаты", alias="receiptDate")
    document_date: Optional[str] = Field(description="Дата документа", alias="documentDate")
    number_TTN: Optional[str] = Field(description="Номер ТТН", alias="numberTtn")
    city: Optional[str] = Field(description="Город")
    format: Optional[str] = Field(description="Формат")
    promo_type: Optional[str] = Field(description="Вид промо", alias="promoType")
    promo_start_date: Optional[datetime.datetime] = Field(description="Дата начала промо", alias="promoStartDate")
    promo_end_date: Optional[datetime.datetime] = Field(description="Дата окончания промо", alias="promoEndDate")
    promo_start_date_purchase: Optional[datetime.datetime] = Field(description="Дата начала закупки на промо",
                                                                   alias="promoStartDatePurchase")
    promo_end_date_purchase: Optional[datetime.datetime] = Field(description="Дата окончания закупки на промо",
                                                                 alias="promoEndDatePurchase")
    order_status: OrderStatuses = Field(escription="Статус заказа", alias='orderStatus')
