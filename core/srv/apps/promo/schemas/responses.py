from core.base.schemas.responses import SuccessResponseData
from typing import List

from core.srv.apps.promo.schemas.data import CellsAvailableData, CitiesData, PromoProposalData, PromoAgreementData, \
    PromoProposalApprovalData, PromoProposalCreateData


class CellsAvailableSuccessResponseData(SuccessResponseData):
    data: List[CellsAvailableData]


class CitiesSuccessResponseData(SuccessResponseData):
    data: List[CitiesData]


class PromoProposalSuccessResponseData(SuccessResponseData):
    data: List[PromoProposalData]


class PromoAgreementSuccessResponseData(SuccessResponseData):
    data: List[PromoAgreementData]


class PromoProposalApprovalSuccessResponseData(SuccessResponseData):
    data: List[PromoProposalApprovalData]


class PromoProposalCreateSuccessResponseData(SuccessResponseData):
    data: PromoProposalCreateData
