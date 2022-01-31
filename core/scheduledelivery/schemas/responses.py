from typing import Optional, List
from core.scheduledelivery.schemas.data import ObjectData, ShopsData, ScheduleDeliveryData, \
    ScheduleDeliveryConditionData, ScheduleDeliveryApplicationsData, WaresGroupData, \
    ApplicationStatusData, ScheduleDeliveryApplicationConditionSuccessResponseData, ApplicationsStatisticsData
from core.base.schemas.responses import SuccessResponseData


class CitiesSuccessResponseData(SuccessResponseData):
    data: List[ObjectData]


class AvailableShopsSuccessResponseData(SuccessResponseData):
    data: List[ShopsData]


class ScheduleDeliverySuccessResponseData(SuccessResponseData):
    data: List[ScheduleDeliveryData]


class ScheduleDeliveryCondSuccessResponseData(SuccessResponseData):
    data: List[ScheduleDeliveryConditionData]


class ScheduleDeliveryApplicationsSuccessResponseData(SuccessResponseData):
    data: List[ScheduleDeliveryApplicationsData]


class ScheduleDeliveryApplicationConditionSuccessResponseData(SuccessResponseData):
    data: ScheduleDeliveryApplicationConditionSuccessResponseData


class ScheduleDeliveryApplicationStatusSuccessResponseData(SuccessResponseData):
    data: List[ApplicationStatusData]
    # data: List[ObjectData]


class ScheduleDeliveryApplicationFromSuccessResponseData(SuccessResponseData):
    data: List[ObjectData]


class AvailableWaresGroupsSuccessResponseData(SuccessResponseData):
    data: List[WaresGroupData]


class AvailableProducersSuccessResponseData(SuccessResponseData):
    data: List[ObjectData]


class AvailableTempModeSuccessResponseData(SuccessResponseData):
    data: List[ObjectData]


class ScheduleDeliveryAvailableSendingSuccessResponseData(SuccessResponseData):
    data: List[ObjectData]


class ScheduleDeliveryApplicationPeriodicitySuccessResponseData(SuccessResponseData):
    data: List[ObjectData]


class ScheduleDeliveryApplicationsStatisticsSuccessResponseData(SuccessResponseData):
    data: ApplicationsStatisticsData

