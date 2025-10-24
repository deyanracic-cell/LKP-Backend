from typing import List

from core.api.apps.merchandising.schemas.report.body import ProductivityReportItem, ScheduleReportItem
from core.base.schemas.responses import SuccessResponseData


class ProductivityReportResponseData(SuccessResponseData):
    """Отчет по продуктивности"""

    data: List[ProductivityReportItem]


class ScheduleReportResponseData(SuccessResponseData):
    """График работы мерчендайзеров"""

    data: List[ScheduleReportItem]
