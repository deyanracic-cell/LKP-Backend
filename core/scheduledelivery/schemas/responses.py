from typing import Optional, List
from core.scheduledelivery.schemas.data import CitiesData, FormatsShopsData, ScheduleDeliveryData, \
    ScheduleDeliveryConditionData
from core.base.schemas.responses import SuccessResponseData


class CitiesSuccessResponseData(SuccessResponseData):
    data: List[CitiesData]


class FormatsSuccessResponseData(SuccessResponseData):
    data: List[FormatsShopsData]


class ScheduleDeliverySuccessResponseData(SuccessResponseData):
    data: List[ScheduleDeliveryData]


class ScheduleDeliveryCondSuccessResponseData(SuccessResponseData):
    data: List[ScheduleDeliveryConditionData]

