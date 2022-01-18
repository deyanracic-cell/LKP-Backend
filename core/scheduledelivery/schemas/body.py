from typing import Optional

from pydantic import BaseModel, Field
import datetime


class SupplierBody(BaseModel):
    id: str = Field(..., description="ID поставщика")


class ScheduleDeliveryBody(BaseModel):
    id: str = Field(..., description="ID поставщика")
    date_from: str = Field(..., description="Дата начала поиска")
    date_to: str = Field(..., description="Дата окончания поиска")
    formats_shops: str = Field(description="Форматы магазинов")
    shops: str = Field(description="Список магазинов")


class ScheduleDeliveryApplicationData(BaseModel):
    shop_list: str = Field(description="Список id магазинов", alias="shopList")
    wares_groups: str = Field(description="Список id товарных групп", alias="waresGroups")
    producers: str = Field(description="Список id производителей", alias="producers")
    temp_mode: str = Field(description="Список id температурных режимов", alias="tempMode")
    periodicity: int = Field(..., description="Периодичность поставки. кол-во", alias="periodicity")
    # periodicity_value: str = Field(..., description="Периодичность поставки", alias="periodicityValue")
    weekends_order: str = Field(..., description="Список выходных дней для заказа", alias="weekendsOrder")
    time_order: str = Field(..., description="Время до которого нужно сделать заказ", alias="timeOrder")
    # time_order: datetime.time = Field(..., description="Время до которого нужно сделать заказ", alias="timeOrder")
    sending: str = Field(..., description="Способ отправки, id", alias="sending")
    count_days_delivery: int = Field(..., description="Срок поставки в днях", alias="countDaysDelivery")
    day_delivery: str = Field(..., description="Список дней поставки", alias="dayDelivery")
    weekends_delivery: str = Field(..., description="Выходные дни для отгрузки", alias="weekendsDelivery")
    date_from: str = Field(description="Дата применения графика, если пусто - сразу", alias="dateFrom")
    # date_from: datetime.date = Field(description="Дата применения графика, если пусто - сразу", alias="dateFrom")
    comment: str = Field(description="Комментарий", alias="comment")


class ScheduleDeliveryApplicationBody(BaseModel):
    old_data: Optional[ScheduleDeliveryApplicationData]
    new_data: ScheduleDeliveryApplicationData
    supplier_code: str = Field(..., description="Код поставщика", alias="supplierCode")
    application_id: str = Field(description="Код поставщика", alias="applicationId")


class ScheduleDeliverySendApplicationBody(BaseModel):
    id: str = Field(description="ID заявки", alias="id")


