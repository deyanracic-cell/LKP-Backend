from core.base.schemas.responses import SuccessResponseData
from typing import List

from core.srv.apps.promo.schemas.data import CellsAvailableData, CitiesData, PromoProposalData, PromoAgreementData, \
    PromoProposalApprovalData, PromoProposalCreateData


class CellsAvailableSuccessResponseData(SuccessResponseData):
    data: CellsAvailableData


class CitiesSuccessResponseData(SuccessResponseData):
    data: CitiesData


class PromoProposalSuccessResponseData(SuccessResponseData):
    data: PromoProposalData


class PromoAgreementSuccessResponseData(SuccessResponseData):
    data: PromoAgreementData


class PromoProposalApprovalSuccessResponseData(SuccessResponseData):
    data: PromoProposalApprovalData


class PromoProposalCreateSuccessResponseData(SuccessResponseData):
    data: PromoProposalCreateData
