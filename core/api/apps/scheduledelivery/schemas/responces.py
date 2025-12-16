from typing import List, Optional

from core.api.apps.scheduledelivery.schemas.data import (
    ApplicationsStatisticsData,
    ApplicationStatusData,
    ChangeApplicationData,
    ObjectData,
    PeriodData,
    PossibleOptionsData,
    ScheduleDeliveryApplicationConditionSuccessData,
    ScheduleDeliveryApplicationsData,
    ScheduleDeliveryConditionData,
    ScheduleDeliveryData,
    SettingsData,
    StoresData,
    WaresGroupData,
    WaresGroupsFromSupplier,
)
from core.base.schemas.responses import SuccessResponseData


class CitiesSuccessResponseData(SuccessResponseData):
    data: List[ObjectData]


class AvailableStoresSuccessResponseData(SuccessResponseData):
    data: List[StoresData]


class ScheduleDeliverySuccessResponseData(SuccessResponseData):
    data: List[ScheduleDeliveryData]


class ScheduleDeliveryCondSuccessResponseData(SuccessResponseData):
    data: List[ScheduleDeliveryConditionData]


class ScheduleDeliveryApplicationsSuccessResponseData(SuccessResponseData):
    data: List[ScheduleDeliveryApplicationsData]


class ScheduleDeliveryApplicationConditionSuccessResponseData(SuccessResponseData):
    data: ScheduleDeliveryApplicationConditionSuccessData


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


class ScheduleDeliverySettingsSuccessResponseData(SuccessResponseData):
    data: Optional[SettingsData]


class ExcelSuccessResponseData(SuccessResponseData):
    data: str


class ChangeApplicationSuccessResponseData(SuccessResponseData):
    data: ChangeApplicationData


class ScheduleDeliveryPossibleOptionsSuccessResponseData(SuccessResponseData):
    data: List[PossibleOptionsData]


class ScheduleDeliveryPeriodSuccessResponseData(SuccessResponseData):
    data: PeriodData


class WaresGroupsFromSupplierResponseData(SuccessResponseData):
    data: List[WaresGroupsFromSupplier]
