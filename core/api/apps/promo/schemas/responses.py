from typing import List

from core.api.apps.promo.schemas.data import (
    CellsAvailableData,
    CitiesData,
    PromoAgreementData,
    PromoProposalCreateData,
    PromoProposalData,
)
from core.base.schemas.responses import SuccessResponseData


class CellsAvailableSuccessResponseData(SuccessResponseData):
    data: List[CellsAvailableData]


class CitiesSuccessResponseData(SuccessResponseData):
    data: List[CitiesData]


class PromoProposalSuccessResponseData(SuccessResponseData):
    data: PromoProposalData


class PromoAgreementSuccessResponseData(SuccessResponseData):
    data: PromoAgreementData


class PromoProposalApprovalSuccessResponseData(SuccessResponseData):
    data: PromoProposalData


class PromoProposalCreateSuccessResponseData(SuccessResponseData):
    data: PromoProposalCreateData
