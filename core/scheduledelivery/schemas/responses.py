from typing import Optional, List
from core.scheduledelivery.schemas.data import CitiesData, ShopsData, ScheduleDeliveryData, \
    ScheduleDeliveryConditionData
from core.base.schemas.responses import SuccessResponseData


class CitiesSuccessResponseData(SuccessResponseData):
    data: List[CitiesData]


class AvailableShopsSuccessResponseData(SuccessResponseData):
    data: List[ShopsData]


class ScheduleDeliverySuccessResponseData(SuccessResponseData):
    data: List[ScheduleDeliveryData]


class ScheduleDeliveryCondSuccessResponseData(SuccessResponseData):
    data: List[ScheduleDeliveryConditionData]

