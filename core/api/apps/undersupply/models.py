import enum
import datetime
from typing import List, Optional
from odmantic import Field, Model


class OrderStatuses(enum.Enum):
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
    quantity_ordered: Optional[int] = Field(description="Количество заказано")
    sum_ordered: Optional[float] = Field(description="Сумма заказано")
    quantity_brought: Optional[int] = Field(description="Количество привезено")
    sum_brought: Optional[float] = Field(description="Сумма заказано")
    quantity_underdelivery: Optional[int] = Field(description="Количество недопоставлено")
    sum_underdelivery: Optional[float] = Field(description="Сумма недопоставлено")
    segment: Optional[str] = Field(description="Сегмент")
    category: Optional[str] = Field(description="Категория номенклатуры")
    family: Optional[str] = Field(description="Семья номенклатуры")
    item_code: Optional[str] = Field(description="Код номенклатуры")
    supplier_code: Optional[str] = Field(description="Код поставщика")
    producer: Optional[str] = Field(description="Производитель")
    order_number: Optional[str] = Field(description="Номер заказа")
    order_date: Optional[datetime.datetime] = Field(description="Дата заказа")
    receipt_date: Optional[datetime.datetime] = Field(description="Дата оплаты")
    document_date: Optional[str] = Field(description="Дата документа")
    number_TTN: Optional[str] = Field(description="Номер ТТН")
    city: Optional[str] = Field(description="Город")
    format: Optional[str] = Field(description="Формат")
    promo_type: Optional[str] = Field(description="Вид промо")
    promo_start_date: Optional[datetime.datetime] = Field(description="Дата начала промо")
    promo_end_date: Optional[datetime.datetime] = Field(description="Дата окончания промо")
    promo_start_date_purchase: Optional[datetime.datetime] = Field(description="Дата начала закупки на промо")
    promo_end_date_purchase: Optional[datetime.datetime] = Field(description="Дата окончания закупки на промо")
    order_status: OrderStatuses = Field(description="Статус заказа")
