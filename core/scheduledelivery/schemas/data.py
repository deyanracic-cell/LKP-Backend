import datetime
from typing import List, Optional
from pydantic import Field
from core.base.schemas.odm.core import BaseModelSchemaODM


class ProducerData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор производителя")
    value: Optional[str] = Field(description="Наименование производителя")


class CitiesData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор города")
    value: Optional[str] = Field(description="Город")


class FormatData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор формата магазина")
    value: Optional[str] = Field(description="Наименование формата магазина")


class ShopsData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор магазина")
    value: Optional[str] = Field(description="Наименование магазина")
    city: Optional[CitiesData] = Field(description="Город")
    format: Optional[FormatData] = Field(description="Формат магазина")


class WaresGroupData(BaseModelSchemaODM):
    id: Optional[int] = Field(description="Идентификатор товарной группы")
    value: Optional[str] = Field(description="Наименование товарной группы")


class SchedulePropsData(BaseModelSchemaODM):
    date_order: Optional[datetime.date] = Field(description="Дата заказа (на основании срока поставки)")
    time_order: Optional[datetime.time] = Field(description="Время до которого нужно сделать заказ")
    sending: Optional[str] = Field(description="Способ отправки")
    wares_groups: List[WaresGroupData] = Field(description="Список товарных групп")
    producers: List[ProducerData] = Field(description="Список производителей")


class ScheduleData(BaseModelSchemaODM):
    date: Optional[datetime.date] = Field(description="Дата доставки")
    props_data: List[SchedulePropsData] = Field(description="Список свойств доставки по дням")


class ScheduleDeliveryData(BaseModelSchemaODM):
    # shop: Optional[ShopsData] = Field(description="Магазин")
    id: Optional[str] = Field(description="Идентификатор магазина")
    value: Optional[str] = Field(description="Наименование магазина")
    city: Optional[CitiesData] = Field(description="Город")
    format: Optional[FormatData] = Field(description="Формат магазина")
    schedule_delivery: Optional[List[ScheduleData]] = Field(description="Список всех дат в периоде")


class ScheduleDeliveryConditionData(BaseModelSchemaODM):
    shop_list: List[ShopsData] = Field(description="Список магазинов")
    wares_groups: List[WaresGroupData] = Field(description="Список товарных групп")
    producers: List[ProducerData] = Field(description="Список производителей")
    periodicity: Optional[str] = Field(description="Периодичность поставки")
    weekends_order: Optional[str] = Field(description="Список выходных дней для заказа")
    time_order: Optional[datetime.time] = Field(description="Время до которого нужно сделать заказ")
    sending: Optional[str] = Field(description="Способ отправки")
    count_days_delivery: Optional[int] = Field(description="Срок поставки в днях")
    day_delivery: Optional[str] = Field(description="Список дней поставки")
    weekends_delivery: Optional[str] = Field(description="Выходные дни для отгрузки")
