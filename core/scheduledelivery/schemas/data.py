import datetime
from typing import List, Optional, Union
from pydantic import Field
from core.base.schemas.odm.core import BaseModelSchemaODM


class ObjectData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор")
    value: Optional[str] = Field(description="Наименование")


class ApplicationStatusData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор")
    value: Optional[str] = Field(description="Наименование")
    editable: Optional[bool] = Field(description="Можно ли редактировать заявки")


class PeriodicityData(BaseModelSchemaODM):
    value: Optional[int] = Field(description="Кол-во недель")
    name: Optional[str] = Field(description="Текст")


class ShopsData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор магазина")
    value: Optional[str] = Field(description="Наименование магазина")
    city: Optional[ObjectData] = Field(description="Город")
    format: Optional[ObjectData] = Field(description="Формат магазина")


class WaresGroupData(BaseModelSchemaODM):
    id: Optional[int] = Field(description="Идентификатор товарной группы")
    value: Optional[str] = Field(description="Наименование товарной группы")


class SchedulePropsData(BaseModelSchemaODM):
    date_order: Optional[Union[datetime.date, str]] = Field(description="Дата заказа (на основании срока поставки)")
    time_order: Optional[Union[datetime.time, str]] = Field(description="Время до которого нужно сделать заказ")
    sending: Optional[ObjectData] = Field(description="Способ отправки")
    wares_groups: List[WaresGroupData] = Field(description="Список товарных групп")
    producers: List[ObjectData] = Field(description="Список производителей")
    temp_mode: List[ObjectData] = Field(description="Список температурных режимов")


class ScheduleData(BaseModelSchemaODM):
    date: Optional[datetime.date] = Field(description="Дата доставки")
    props_data: List[SchedulePropsData] = Field(description="Список свойств доставки по дням")


class ScheduleDeliveryData(BaseModelSchemaODM):
    # shop: Optional[ShopsData] = Field(description="Магазин")
    id: Optional[str] = Field(description="Идентификатор магазина")
    value: Optional[str] = Field(description="Наименование магазина")
    city: Optional[ObjectData] = Field(description="Город")
    format: Optional[ObjectData] = Field(description="Формат магазина")
    schedule_delivery: Optional[List[ScheduleData]] = Field(description="Список дат с графиками в периоде")


class ScheduleDeliveryDaysData(BaseModelSchemaODM):
    day: Optional[str] = Field(description="День недели доставки")
    order_days: Optional[int] = Field(description="За сколько дней заказ")


class ScheduleDeliveryConditionData(BaseModelSchemaODM):
    shop_list: List[ShopsData] = Field(description="Список магазинов")
    wares_groups: List[WaresGroupData] = Field(description="Список товарных групп")
    producers: List[ObjectData] = Field(description="Список производителей")
    # periodicity: Optional[str] = Field(description="Периодичность поставки")
    periodicity: Optional[PeriodicityData] = Field(description="Периодичность поставки")
    weekends_order: Optional[str] = Field(description="Список выходных дней для заказа")
    time_order: Optional[Union[datetime.time, str]] = Field(description="Время до которого нужно сделать заказ")
    sending: Optional[ObjectData] = Field(description="Способ отправки")
    # count_days_delivery: Optional[int] = Field(description="Срок поставки в днях")
    # day_delivery: Optional[str] = Field(description="Список дней поставки")
    weekends_delivery: Optional[str] = Field(description="Выходные дни для отгрузки")
    temp_mode: List[ObjectData] = Field(description="Список температурных режимов")
    date_from: Optional[Union[datetime.date, str]] = Field(description="Дата применения графика, если пусто - сразу")
    # order_days: Optional[int] = Field(description="За сколько дней заказ")
    is_common: Optional[bool] = Field(description="Признак общий или индивидуальный график")
    delivery_days: Optional[List[ScheduleDeliveryDaysData]] = Field(description="Список дней поставки")


class ScheduleDeliveryApplicationsData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор заявки")
    number: Optional[str] = Field(description="Наименование заявки")
    date: Optional[datetime.datetime] = Field(description="Дата заявки")
    status: Optional[ApplicationStatusData] = Field(description="Статус заявки")
    applicant: Optional[ObjectData] = Field(description="Создатель заявки")
    comment: Optional[str] = Field(description="Коментарий")
    need_approval_supplier: Optional[bool] = Field(description="Статус и создатель заявки позволяет согласовать "
                                                               "поставщику")
    comment_status: Optional[str] = Field(description="Статус комментария заявки")


class ScheduleDeliveryApplicationConditionSuccessData(BaseModelSchemaODM):
    old_data: Optional[Union[ScheduleDeliveryConditionData, dict]] = Field(description="Текущие условия поставок")
    new_data: Optional[ScheduleDeliveryConditionData] = Field(description="Новые условия поставок")
    sd_application_id: Optional[str] = Field(description="Заявка на изменение условий поставок")
    date_from: Optional[Union[datetime.date, str]] = Field(description="Дата применения графика")


class ApplicationsStatisticsData(BaseModelSchemaODM):
    creating: Optional[int] = Field(description="Кол-во созданных заявок")
    to_be_agreed: Optional[int] = Field(description="Кол-во заявок, требующих согласование")
    to_be_agreed_supplier: Optional[int] = Field(description="Кол-во заявок, требующих согласование поставщика")
    to_be_agreed_manager: Optional[int] = Field(description="Кол-во заявок, требующих согласование менеджера")
    overdue: Optional[int] = Field(description="Кол-во просроченных заявок")