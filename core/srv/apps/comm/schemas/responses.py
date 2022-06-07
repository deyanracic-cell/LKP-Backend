from core.base.schemas.responses import SuccessResponseData
from typing import List

from core.srv.apps.comm.schemas.data import SuppliersData, Value


class SegmentsUserSuccessResponseData(SuccessResponseData):
    data: List[str]


class SegmentsSuccessResponseData(SuccessResponseData):
    data: List[str]


class SuppliersSuccessResponseData(SuccessResponseData):
    data: SuppliersData


class ValuesSuccessResponseData(SuccessResponseData):
    data: List[Value]