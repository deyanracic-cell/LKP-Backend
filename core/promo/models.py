from typing import List, Optional
from odmantic import Model, Field
from datetime import date


class PromoProposalCitiesLine(Model):
    """
    Модель строки городов (групп магазинов)
    """
    cityID: str = Field(regex='[0-9a-f-]{5}[0-9a-f-]{5}[0-9a-f-]{5}[0-9a-f-]{5}', min_length=36, max_length=36)


class PromoProposalCitiesItem(Model):
    """
    Модель строки городов (групп магазинов)
    """
    id: str = Field(primary_field=True)
    count: int
    price: float


class PromoProposal(Model):
    """
    Модель предложения на промо
    """
    supplierCode: str
    periodStart: date
    periodEnd: date
    purchaseStart: date
    purchaseEnd: date
    cellID: str = Field(regex='[0-9a-f-]{5}[0-9a-f-]{5}[0-9a-f-]{5}[0-9a-f-]{5}', min_length=36, max_length=36)
    cities: List[PromoProposalCitiesLine]
    items: List[PromoProposalCitiesItem]