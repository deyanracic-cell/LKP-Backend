from typing import List

from core.api.apps.comm.schemas.data import Value
from core.api.apps.outsourcing.schemas.data import (
    ApplicationAttachmentsListData,
    IdData,
    OutsourcingApplicationComplete,
    OutsourcingApplicationDayEmployeeData,
    OutsourcingApplicationSplit,
    OutsourcingApplicationsWithPagesData,
    OutsourcingEmployeeData,
    OutsourcingEmployeeStatusData,
    OutsourcingEmployeesWorkTimeData,
    OutsourcingEmployeesWorkTypeData,
    OutsourcingPlanFactDivergenceReport,
    OutsourcingPretensionData,
    OutsourcingPretensionInfoData,
    OutsourcingQualityReportData,
    OutsourcingSheetCompletedReportData,
    OutsourcingStatisticData,
)
from core.base.schemas.responses import SuccessResponseData


class GetOutsourcingStatisticSuccessResponseData(SuccessResponseData):
    """Статистика сервиса"""

    data: OutsourcingStatisticData


class ExcelSuccessResponseData(SuccessResponseData):
    data: str


class ApplicationsSuccessResponseData(SuccessResponseData):
    data: OutsourcingApplicationsWithPagesData


class ValueSuccessResponseData(SuccessResponseData):
    data: List[Value]


class EmployeesSuccessResponseData(SuccessResponseData):
    data: List[OutsourcingEmployeeData]


class PretensionsSuccessResponseData(SuccessResponseData):
    data: List[OutsourcingPretensionData]


class EmployeesWorkTypeSuccessResponseData(SuccessResponseData):
    data: List[OutsourcingEmployeesWorkTypeData]


class EmployeesWorkTimeSuccessResponseData(SuccessResponseData):
    data: List[OutsourcingEmployeesWorkTimeData]


class IdSuccessResponseData(SuccessResponseData):
    data: IdData


class ApplicationAttachmentsSuccessResponseData(SuccessResponseData):
    data: List[ApplicationAttachmentsListData]


class OutsourcingPretensionInfoSuccessResponseData(SuccessResponseData):
    data: OutsourcingPretensionInfoData


class OutsourcingApplicationDayEmployeesResponseData(SuccessResponseData):
    data: List[OutsourcingApplicationDayEmployeeData]


class StatusEmployeeSuccessResponseData(SuccessResponseData):
    data: OutsourcingEmployeeStatusData


class OutsourcingSheetCompletedReportSuccessResponseData(SuccessResponseData):
    data: OutsourcingSheetCompletedReportData


class OutsourcingPlanFactReportSuccessResponseData(SuccessResponseData):
    data: OutsourcingPlanFactDivergenceReport


class OutsourcingQualityReportSuccessResponseData(SuccessResponseData):
    data: OutsourcingQualityReportData


class OutsourcingApplicationCompleteData(SuccessResponseData):
    data: OutsourcingApplicationComplete


class OutsourcingApplicationSplitData(SuccessResponseData):
    data: OutsourcingApplicationSplit
