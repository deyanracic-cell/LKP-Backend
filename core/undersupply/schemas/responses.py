from core.base.schemas.responses import SuccessResponseData
from core.undersupply.schemas.data import UndersupplyTableData, UndersupplyActualServiceLevelItem
from typing import List


class GetUndersypplyTableSuccessResponseData(SuccessResponseData):
    data: UndersupplyTableData


class GetUndersypplyReportActualServiceLevelSuccessResponseData(SuccessResponseData):
    data: List[UndersupplyActualServiceLevelItem]
