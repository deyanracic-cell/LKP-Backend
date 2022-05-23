import datetime
from typing import List, Optional
from pydantic import Field
from core.base.schemas.odm.core import BaseModelSchemaODM


class Value(BaseModelSchemaODM):
    id: str
    value: str


class CellsAvailableData(BaseModelSchemaODM):
    id: str


class CitiesData(BaseModelSchemaODM):
    id: str


class PromoProposalData(BaseModelSchemaODM):
    id: str


class PromoAgreementData(BaseModelSchemaODM):
    id: str


class PromoProposalApprovalData(BaseModelSchemaODM):
    id: str


class PromoProposalCreateData(BaseModelSchemaODM):
    id: str