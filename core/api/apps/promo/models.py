from datetime import date
from typing import List

from odmantic import Field, Model


class PromoProposalCitiesLine(Model):
    """
    Модель строки городов (групп магазинов)
    """

    cityID: str = Field(regex="[0-9a-f-]{8}[0-9a-f-]{4}[0-9a-f-]{4}[0-9a-f-]{4}[0-9a-f-]{12}")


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

    id: str = Field(
        primary_field=True,
        regex="[0-9a-f-]{8}[0-9a-f-]{4}[0-9a-f-]{4}[0-9a-f-]{4}[0-9a-f-]{12}",
        default="00000000-0000-0000-0000-000000000000",
    )
    supplierCode: str
    periodStart: date
    periodEnd: date
    purchaseStart: date
    purchaseEnd: date
    cellID: str = Field(regex="[0-9a-f-]{8}[0-9a-f-]{4}[0-9a-f-]{4}[0-9a-f-]{4}[0-9a-f-]{12}")
    cities: List[PromoProposalCitiesLine]
    items: List[PromoProposalCitiesItem]
