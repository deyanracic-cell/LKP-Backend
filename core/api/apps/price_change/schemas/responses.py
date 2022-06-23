from core.base.schemas.responses import SuccessResponseData
from typing import List

from core.api.apps.price_change.schemas.data import WaresGroupsData, ApplicationsData, WaresGroupListWaresData, Value


class WaresGroupsSuccessResponseData(SuccessResponseData):
    data: List[WaresGroupsData]


class ApplicationsSuccessResponseData(SuccessResponseData):
    data: List[ApplicationsData]


class ExcelSuccessResponseData(SuccessResponseData):
    data: str


class WaresGroupListWaresSuccessResponseData(SuccessResponseData):
    data: List[WaresGroupListWaresData]


class FormatsSuccessResponseData(SuccessResponseData):
    data: List[Value]

