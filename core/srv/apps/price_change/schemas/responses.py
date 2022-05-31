from core.base.schemas.responses import SuccessResponseData
from typing import List

from core.srv.apps.price_change.schemas.data import WaresGroupsData, ApplicationsData


class WaresGroupsSuccessResponseData(SuccessResponseData):
    data: List[WaresGroupsData]


class ApplicationsSuccessResponseData(SuccessResponseData):
    data: List[ApplicationsData]


class ExcelSuccessResponseData(SuccessResponseData):
    data: str

