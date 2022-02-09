from typing import Optional, Union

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
    shops_list: str = Field(description="Список id магазинов", alias="shopList")
    wares_groups: str = Field(description="Список id товарных групп", alias="waresGroups")
    producers: str = Field(description="Список id производителей", alias="producers")
    temp_modes: str = Field(description="Список id температурных режимов", alias="tempMode")
    periodicity: int = Field(..., description="Периодичность поставки. кол-во", alias="periodicity")
    weekends_order: str = Field(..., description="Список выходных дней для заказа", alias="weekendsOrder")
    time_order: str = Field(..., description="Время до которого нужно сделать заказ",
    # time_order: Union[datetime.time, str] = Field(..., description="Время до которого нужно сделать заказ",
                                                  alias="timeOrder")
    sending: str = Field(..., description="Способ отправки, id", alias="sending")
    # count_days_delivery: int = Field(..., description="Срок поставки в днях", alias="countDaysDelivery")
    day_delivery: str = Field(..., description="Список дней поставки", alias="dayDelivery")
    weekends_delivery: str = Field(..., description="Выходные дни для отгрузки", alias="weekendsDelivery")
    date_from: str = Field(description="Дата применения графика, если пусто - сразу",
    # date_from: Union[datetime.date, str] = Field(description="Дата применения графика, если пусто - сразу",
                                                 alias="dateFrom")
    comment: str = Field(description="Комментарий", alias="comment")


class ScheduleDeliveryApplicationBody(BaseModel):
    old_data: Optional[Union[ScheduleDeliveryApplicationData, dict]] = Field(...,
                                                                             description="Текущие условия поставки",
                                                                             alias="oldData")
    new_data: Optional[ScheduleDeliveryApplicationData] = Field(..., description="Новые условия поставки",
                                                                alias="newData")
    supplier_code: str = Field(..., description="Код поставщика", alias="supplierCode")
    sd_application_id: str = Field(description="ID заявки", alias="sdApplicationId")
    user_uuid: str = Field(description="UUID создателязаявки", alias="userUuid")


class ScheduleDeliverySendApplicationBody(BaseModel):
    sd_application_id: str = Field(description="ID заявки", alias="sdApplicationId")
    user_uuid: str = Field(description="UUID пользователя", alias="userUuid")


class ScheduleDeliveryChgApprovalApplicationBody(BaseModel):
    sd_application_id: str = Field(description="ID заявки", alias="sdApplicationId")
    approval: bool = Field(description="Согласовано/Отклонено", alias="approval")
    comment: str = Field(description="Комментарий", alias="comment")
    user_uuid: str = Field(description="UUID согласователя", alias="userUuid")

