from core.base.schemas.responses import SuccessResponseData
from typing import List

from core.api.apps.comm.schemas.data import SuppliersData, Value, WaresGroupCommData


class SegmentsUserSuccessResponseData(SuccessResponseData):
    data: List[str]


class SegmentsSuccessResponseData(SuccessResponseData):
    data: List[str]


class SuppliersSuccessResponseData(SuccessResponseData):
    data: SuppliersData


class ValuesSuccessResponseData(SuccessResponseData):
    data: List[Value]


class WaresGroupsCommSuccessResponseData(SuccessResponseData):
    data: List[WaresGroupCommData]
