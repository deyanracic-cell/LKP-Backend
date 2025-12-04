from typing import List

from core.api.apps.price_change.schemas.data import (
    ApplicationAttachmentsListData,
    ApplicationGetData,
    ApplicationsData,
    ApplicationsStatisticsData,
    ApplicationWaresListData,
    IdData,
    Value,
    WaresGroupListWaresData,
    WaresGroupsData,
    WaresHistoryData,
    WaresRulesData,
)
from core.base.schemas.responses import SuccessResponseData


class WaresGroupsSuccessResponseData(SuccessResponseData):
    data: List[WaresGroupsData]


class ApplicationsSuccessResponseData(SuccessResponseData):
    data: List[ApplicationsData]


class ExcelSuccessResponseData(SuccessResponseData):
    data: str


class WaresGroupListWaresSuccessResponseData(SuccessResponseData):
    data: List[WaresGroupListWaresData]


class DirectionsSuccessResponseData(SuccessResponseData):
    data: List[Value]


class IdSuccessResponseData(SuccessResponseData):
    data: IdData


class WaresHistorySuccessResponseData(SuccessResponseData):
    data: List[WaresHistoryData]


class ApplicationGetSuccessResponseData(SuccessResponseData):
    data: ApplicationGetData


class ApplicationAppoveSuccessResponseData(SuccessResponseData):
    data: List[ApplicationGetData]


class ApplicationCreatedSuccessResponseData(SuccessResponseData):
    data: List[ApplicationGetData]


class WaresListExcelSuccessResponseData(SuccessResponseData):
    data: List[ApplicationWaresListData]


class ApplicationAttachmentsSuccessResponseData(SuccessResponseData):
    data: List[ApplicationAttachmentsListData]


class WaresRulesSuccessResponseData(SuccessResponseData):
    data: WaresRulesData


class PriceApplicationsStatisticsSuccessResponseData(SuccessResponseData):
    data: ApplicationsStatisticsData
