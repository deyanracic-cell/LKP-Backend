from typing import List, Union

from core.api.apps.undersupply.schemas.data import (
    AttachmentsRegistrySuccessData,
    PenaltyInfo,
    PenaltyRegistry,
    UndersupplyActualServiceLevelItem,
    UndersupplyParams,
    UndersupplyTableData,
    Value,
)
from core.base.schemas.responses import SuccessResponseData


class GetUndersypplyTableSuccessResponseData(SuccessResponseData):
    data: UndersupplyTableData


class GetUndersypplyReportActualServiceLevelSuccessResponseData(SuccessResponseData):
    data: List[UndersupplyActualServiceLevelItem]


class GetPenaltyInfoSuccessResponseData(SuccessResponseData):
    data: PenaltyInfo


class GetPenaltyRegistrySuccessResponseData(SuccessResponseData):
    data: List[PenaltyRegistry]


class GetPaymentSuccessResponseData(SuccessResponseData):
    data: List[Value]


class GetUndersypplyParamsSuccessResponseData(SuccessResponseData):
    data: UndersupplyParams


class GetUndersypplyReasonSuccessResponseData(SuccessResponseData):
    data: List[Value]


class GetUndersypplyExcelSuccessResponseData(SuccessResponseData):
    data: Union[str, None]


class AttachmentsRegistrySuccessResponseData(SuccessResponseData):
    data: List[AttachmentsRegistrySuccessData]
