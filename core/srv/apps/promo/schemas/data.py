import datetime
from typing import List, Optional
from pydantic import Field
from core.base.schemas.odm.core import BaseModelSchemaODM


class Value(BaseModelSchemaODM):
    id: str
    value: str


class Cities(BaseModelSchemaODM):
    city_id: str = Field(description="УИД города", alias="cityID")
    city_name: str = Field(description="Название", alias="cityName")
    shops_count: str = Field(description="Кол-во магазинов", alias="shopsCount")
    budget: str = Field(description="", alias="budget")


class AvailableCells(BaseModelSchemaODM):
    cell: str = Field(description="название ячейки", alias="cell")
    cell_id: str = Field(description="УИД ячейки", alias="cellID")
    segment_id: str = Field(description="УИД сегмента", alias="segmentID")
    type: str = Field(description="вид выкладки для данной ячейки", alias="type")
    cities: List[Cities] = Field(description="описание городов ячейки, количества магазинов в них и стоимость",
                                 alias="cities")


class CellsAvailableData(BaseModelSchemaODM):
    type_promo: str = Field(description="название вида промо", alias="typePromo")
    id: str = Field(description="УИД настройки промоакции", alias="id")
    date_begin: str = Field(description="начало периода данного вида акции", alias="dateBegin")
    date_end: str = Field(description="окончание периода данного вида акции", alias="dateEnd")
    available_cells: List[AvailableCells] = Field(description="Ячейка промо", alias="availableCells")


class CitiesData(BaseModelSchemaODM):
    id: str = Field(description="УИД города", alias="id")
    city: str = Field(description="Название", alias="city")


class PromoProposalData(BaseModelSchemaODM):
    status: str = Field(description="статус", alias="status")
    promo_id: str = Field(description="УИД промоакции", alias="promoId")
    promo_number: str = Field(description="номер промоакции", alias="promoNumber")


class PromoAgreementData(BaseModelSchemaODM):
    url: str = Field(description="путь к документу промосоглашения", alias="url")


class PromoProposalApprovalData(BaseModelSchemaODM):
    status: str = Field(description="статус", alias="status")


class PromoProposalCreateData(BaseModelSchemaODM):
    budget: str = Field(description="бюджет", alias="budget")
    id: str = Field(description="УИД заявки", alias="id")
    number: str = Field(description="Номер заявки", alias="number")
