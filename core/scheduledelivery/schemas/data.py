import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from core.base.schemas.base import DayOfWeeks
from core.base.schemas.core import BaseModelSchema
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


class ScheduleData(BaseModelSchemaODM):
    date: Optional[datetime.date] = Field(description="Дата доставки")
    activity: Optional[bool] = Field(description="Признак, что в этот день есть график")
    day_of_week: Optional[DayOfWeeks] = Field(description="День недели")
    wares_groups: List[WaresGroupData] = Field(description="Список товарных групп")


class ScheduleDeliveryData(BaseModelSchemaODM):
    shop: Optional[ShopsData] = Field(description="Магазин")
    schedule_delivery: Optional[ScheduleData] = Field(description="Список всех дат в периоде")


class ScheduleDeliveryConditionData(BaseModelSchemaODM):
    shop_list: List[ShopsData] = Field(description="Список магазинов")
    # date: Optional[datetime.date] = Field(description="Дата доставки")
    # day_of_week: Optional[DayOfWeeks] = Field(description="День недели")
    wares_groups: List[WaresGroupData] = Field(description="Список товарных групп")
    producer: List[ProducerData] = Field(description="Список производителей")
    periodicity: Optional[str] = Field(description="Периодичность поставки")
    weekends_order: Optional[List[DayOfWeeks]] = Field(description="Список выходных дней для заказа")
    time_order: Optional[datetime.time] = Field(description="Время до которого нужно сделать заказ")
    sending: Optional[str] = Field(description="Способ отправки")
    count_days_delivery: Optional[int] = Field(description="Срок поставки в днях")
    day_delivery: Optional[List[DayOfWeeks]] = Field(description="Список дней поставки")
    weekends_delivery: Optional[List[DayOfWeeks]] = Field(description="Выходные дни для отгрузки")
