import datetime
from typing import List, Optional, Union
from pydantic import Field
from core.base.data import ObjectData
from core.base.schemas.odm.core import BaseModelSchemaODM


class ApplicationStatusData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор")
    value: Optional[str] = Field(description="Наименование")
    editable: Optional[bool] = Field(description="Можно ли редактировать заявки")


class PeriodicityData(BaseModelSchemaODM):
    value: Optional[int] = Field(description="Кол-во недель")
    name: Optional[str] = Field(description="Текст")


class StoresData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор магазина")
    value: Optional[str] = Field(description="Наименование магазина")
    city: Optional[ObjectData] = Field(description="Город")
    format: Optional[ObjectData] = Field(description="Формат магазина")
    region: Optional[ObjectData] = Field(description="Регион магазина")


class WaresGroupData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор товарной группы")
    value: Optional[str] = Field(description="Наименование товарной группы")


class SchedulePropsData(BaseModelSchemaODM):
    date_order: Optional[Union[datetime.date, str]] = Field(description="Дата заказа (на основании срока поставки)",
                                                            alias="dateOrder")
    time_order: Optional[Union[datetime.time, str]] = Field(description="Время до которого нужно сделать заказ",
                                                            alias="timeOrder")
    sending: Optional[ObjectData] = Field(description="Способ отправки")
    wares_groups: List[WaresGroupData] = Field(description="Список товарных групп", alias="waresGroups")
    producers: List[ObjectData] = Field(description="Список производителей")
    temp_mode: List[ObjectData] = Field(description="Список температурных режимов", alias="tempMode")


class ScheduleData(BaseModelSchemaODM):
    date: Optional[datetime.date] = Field(description="Дата доставки")
    # is_temporary_schedule: Optional[bool] = Field(description="Признак, заявка на временный графика",
    #                                               alias="isTemporarySchedule")
    props_data: List[SchedulePropsData] = Field(description="Список свойств доставки по дням", alias="propsData")


class ScheduleDeliveryData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор магазина")
    value: Optional[str] = Field(description="Наименование магазина")
    city: Optional[ObjectData] = Field(description="Город")
    format: Optional[ObjectData] = Field(description="Формат магазина")
    schedule_delivery: Optional[List[ScheduleData]] = Field(description="Список дат с графиками в периоде",
                                                            alias="scheduleDelivery")
    temporary_schedule_delivery: Optional[List[ScheduleData]] = Field(description="Список дат с временными графиками "
                                                                                  "в периоде",
                                                                      alias="temporaryScheduleDelivery")


class ScheduleDeliveryDaysData(BaseModelSchemaODM):
    day: Optional[str] = Field(description="День недели доставки")
    order_days: Optional[int] = Field(description="За сколько дней заказ", alias="orderDays")


class ScheduleDeliveryConditionData(BaseModelSchemaODM):
    store_list: List[StoresData] = Field(description="Список магазинов", alias="storeList")
    wares_groups: List[WaresGroupData] = Field(description="Список товарных групп", alias="waresGroups")
    producers: List[ObjectData] = Field(description="Список производителей")
    periodicity: Optional[PeriodicityData] = Field(description="Периодичность поставки")
    weekends_order: Optional[str] = Field(description="Список выходных дней для заказа", alias="weekendsOrder")
    time_order: Optional[Union[datetime.time, str]] = Field(description="Время до которого нужно сделать заказ",
                                                            alias="timeOrder")
    sending: Optional[ObjectData] = Field(description="Способ отправки")
    temp_mode: List[ObjectData] = Field(description="Список температурных режимов", alias="tempMode")
    date_from: Optional[Union[datetime.date, str]] = Field(description="Дата применения условия, если пусто - сразу",
                                                           alias="dateFrom")
    date_to: Optional[Union[datetime.date, str]] = Field(description="Дата окончания условия", alias="dateTo")
    is_temporary_schedule: Optional[bool] = Field(description="Признак, заявка на временный графика",
                                                  alias="isTemporarySchedule")
    # is_common: Optional[bool] = Field(description="Признак общий или индивидуальный график", alias="isCommon")
    delivery_days: Optional[List[ScheduleDeliveryDaysData]] = Field(description="Список дней поставки",
                                                                    alias="deliveryDays")


class ScheduleDeliveryApplicationsData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор заявки")
    number: Optional[str] = Field(description="Наименование заявки")
    date: Optional[datetime.datetime] = Field(description="Дата заявки")
    status: Optional[ApplicationStatusData] = Field(description="Статус заявки")
    author: Optional[ObjectData] = Field(description="Автор заявки")
    comment: Optional[str] = Field(description="Комментарий")
    need_approval_supplier: Optional[bool] = Field(description="Статус и создатель заявки позволяет согласовать "
                                                               "поставщику", alias="needApprovalSupplier")
    author_is_supplier: Optional[bool] = Field(description="Создатель - контрагент?", alias="authorIsSupplier")
    comment_status: Optional[str] = Field(description="Статус комментария заявки", alias="commentStatus")
    is_temporary_schedule: Optional[bool] = Field(description="Признак, заявка на временный графика",
                                                  alias="isTemporarySchedule")


class ScheduleDeliveryApplicationConditionSuccessData(BaseModelSchemaODM):
    old_data: Optional[Union[ScheduleDeliveryConditionData, dict]] = Field(description="Текущие условия поставок",
                                                                           alias="oldData")
    new_data: Optional[ScheduleDeliveryConditionData] = Field(description="Новые условия поставок",
                                                              alias="newData")
    sd_application_id: Optional[str] = Field(description="Заявка на изменение условий поставок",
                                             alias="sdApplicationId")
    # date_from: Optional[Union[datetime.date, str]] = Field(description="Дата применения графика",
    #                                                        alias="dateFrom")
    is_application_add_delete: Optional[bool] = Field(description="Признак, заявка на отключение графика",
                                                      alias="isApplicationAddDelete")


class ApplicationsStatisticsData(BaseModelSchemaODM):
    creating: Optional[int] = Field(description="Кол-во созданных заявок")
    to_be_agreed: Optional[int] = Field(description="Кол-во заявок, требующих согласование", alias="toBeAgreed")
    to_be_agreed_supplier: Optional[int] = Field(description="Кол-во заявок, требующих согласование поставщика",
                                                 alias="toBeAgreedSupplier")
    to_be_agreed_manager: Optional[int] = Field(description="Кол-во заявок, требующих согласование менеджера",
                                                alias="toBeAgreedManager")
    overdue: Optional[int] = Field(description="Кол-во просроченных заявок")


class SettingsData(BaseModelSchemaODM):
    crash_by_region: Optional[bool] = Field(description="Отображать условия поставок в разрезе регионов",
                                            alias="crashByRegion")
    crash_by_city: Optional[bool] = Field(description="Отображать условия поставок в разрезе городов",
                                          alias="crashByCity")


class ChangeApplicationData(BaseModelSchemaODM):
    id: Optional[str] = Field(description="Идентификатор")


class PossibleOptionsData(BaseModelSchemaODM):
    wares_group_id: Optional[str] = Field(description="Товарная группа", alias="waresGroupId")
    producer_id: Optional[str] = Field(description="Производитель", alias="producerId")
    temp_mode_id: Optional[str] = Field(description="Температурный режим", alias="tempModeId")


class TemporaryPeriodData(BaseModelSchemaODM):
    date_from: Optional[Union[datetime.date, str]] = Field(description="Начало", alias="dateFrom")
    date_to: Optional[Union[datetime.date, str]] = Field(description="Конец", alias="dateTo")
