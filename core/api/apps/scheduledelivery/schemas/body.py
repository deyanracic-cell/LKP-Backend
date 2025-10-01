from typing import List, Optional, Union

from pydantic import BaseModel, Field, field_validator


class ScheduleDeliveryProductOrderDay(BaseModel):
    """Model for product order days."""

    day: str = Field(..., description="День недели (Пн, Вт, Ср, Чт, Пт, Сб, Вс)", alias="day")
    order_days: Union[int, str, None] = Field(description="Кол-во дней до заказа", alias="orderDays")

    @field_validator("day")
    @classmethod
    def validate_day(cls, v):
        """Validate day is one of allowed values."""
        valid_days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        if v not in valid_days:
            raise ValueError(f'День должен быть одним из: {", ".join(valid_days)}')
        return v

    @field_validator("order_days")
    @classmethod
    def validate_order_days(cls, v):
        """Validate order_days is a valid non-negative number."""
        try:
            days = int(v)
            if days < 0:
                raise ValueError("Количество дней до заказа не может быть отрицательным")
        except ValueError as exc:
            if "invalid literal" in str(exc):
                raise ValueError("Количество дней до заказа должно быть числом") from exc
            raise
        return v


class SupplierBody(BaseModel):
    id: str = Field(..., description="ID поставщика")


class ScheduleDeliveryDeliveryDayBody(BaseModel):
    day: str = Field(description="День недели", alias="day")
    order_days: Union[int, str, None] = Field(description="Кол-во дней до заказа", alias="orderDays")


class ScheduleDeliveryApplicationData(BaseModel):
    stores_list: str = Field(description="Список id магазинов", alias="storeList")
    wares_groups: str = Field(description="Список id товарных групп", alias="waresGroups")
    producers: str = Field(description="Список id производителей", alias="producers")
    temp_modes: str = Field(description="Список id температурных режимов", alias="tempMode")
    periodicity: int = Field(description="Периодичность поставки. кол-во", alias="periodicity")
    weekends_order: str = Field(description="Список выходных дней для заказа", alias="weekendsOrder")
    time_order: str = Field(description="Время до которого нужно сделать заказ", alias="timeOrder")
    sending: str = Field(description="Способ отправки, id", alias="sending")
    date_from: str = Field(description="Дата применения графика, если пусто - сразу", alias="dateFrom")
    date_to: str = Field(description="Дата окончания действия графика, если заполнено - временный", alias="dateTo")
    comment: str = Field(description="Комментарий", alias="comment")
    delivery_days: Optional[List[ScheduleDeliveryDeliveryDayBody]] = Field(
        description="дни поставки и кол-во дней до " "заказа", alias="deliveryDays"
    )
    delivery_days_line: Optional[str] = Field(None, description="Дни поставки", alias="deliveryDaysLine")
    nearest_delivery: Optional[str] = Field(None, description="Ближайшая поставка", alias="nearestDelivery")
    product_order_days: Optional[List[ScheduleDeliveryProductOrderDay]] = Field(
        None, description="Дни заказа продукции", alias="productOrderDays"
    )


class ScheduleDeliveryApplicationBody(BaseModel):
    old_data: Optional[ScheduleDeliveryApplicationData] = Field(description="Текущие условия поставки", alias="oldData")
    new_data: ScheduleDeliveryApplicationData = Field(description="Новые условия поставки", alias="newData")
    supplier_code: str = Field(description="Код поставщика", alias="supplierCode")
    sd_application_id: str = Field(description="ID заявки", alias="sdApplicationId")
    user_uuid: str = Field(description="UUID создателязаявки", alias="userUuid")
    email: Optional[str] = Field(None, description="Email для уведомлений о согласовании", alias="email")
    phone: Optional[str] = Field(None, description="Телефон для уведомлений о согласовании", alias="phone")
    # is_common: bool = Field(description="Общий график / индивидуальный", alias="isCommon")
    is_temporary_schedule: Optional[bool] = Field(
        False, description="Признак, заявка на временный графика", alias="isTemporarySchedule"
    )
    need_send: Optional[bool] = Field(description="Отправить заявку на согласование", alias="needSend")


class ScheduleDeliverySendApplicationBody(BaseModel):
    sd_application_id: str = Field(description="ID заявки", alias="sdApplicationId")
    user_uuid: str = Field(description="UUID пользователя", alias="userUuid")


class ScheduleDeliveryChgApprovalApplicationBody(BaseModel):
    sd_application_id: str = Field(description="ID заявки", alias="sdApplicationId")
    approval: bool = Field(description="Согласовано/Отклонено", alias="approval")
    comment: str = Field(description="Комментарий", alias="comment")
    user_uuid: str = Field(description="UUID согласователя", alias="userUuid")


class ScheduleDeliverySettingsEditBody(BaseModel):
    # login: str = Field(description="логин", alias="login")
    crash_by_region: str = Field(description="Отображать условия поставок в разрезе регионов", alias="crashByRegion")
    crash_by_city: str = Field(description="Отображать условия поставок в разрезе городов", alias="crashByCity")


class ScheduleDeliveryConditionsDeleteBody(BaseModel):
    user_uuid: str = Field(description="UUID пользователя", alias="userUuid")
    supplier_code: str = Field(description="Код поставщика", alias="supplierCode")
    date_from: str = Field(description="Дата применения удаления", alias="dateFrom")
    original_date_from: str = Field(description="Дата применения графика", alias="originalDateFrom")
    stores_list: str = Field(description="Список id магазинов", alias="storeList")
    wares_groups: str = Field(description="Список id товарных групп", alias="waresGroups")
    producers: str = Field(description="Список id производителей", alias="producers")
    temp_modes: str = Field(description="Список id температурных режимов", alias="tempMode")
    comment: str = Field(description="Комментарий", alias="comment")
    is_temporary_schedule: Optional[bool] = Field(
        False, description="Признак, заявка на временный графика", alias="isTemporarySchedule"
    )
