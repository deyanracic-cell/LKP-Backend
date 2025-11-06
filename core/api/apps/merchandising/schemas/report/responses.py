from typing import List

from core.api.apps.merchandising.schemas.report.body import DeactivationReportItem, ScheduleReportItem, StoreData
from core.base.schemas.responses import SuccessResponseData


class ProductivityReportResponseData(SuccessResponseData):
    """Отчет по продуктивности"""

    data: List[StoreData]


class ScheduleReportResponseData(SuccessResponseData):
    """График работы мерчендайзеров"""

    data: List[ScheduleReportItem]


class DeactivationReportResponseData(SuccessResponseData):
    """График работы мерчендайзеров"""

    data: List[DeactivationReportItem]
