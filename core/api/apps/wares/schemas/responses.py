from typing import List

from core.api.apps.wares.schemas.data import ApplicationsData, Value
from core.base.schemas.responses import SuccessResponseData


class ExcelSuccessResponseData(SuccessResponseData):
    data: str


class ApplicationsSuccessResponseData(SuccessResponseData):
    data: List[ApplicationsData]


class ValueSuccessResponseData(SuccessResponseData):
    data: List[Value]
