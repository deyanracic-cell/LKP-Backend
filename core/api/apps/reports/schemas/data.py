from typing import List

from pydantic import Field

from core.base.schemas.core import BaseModelSchema


class TypePenaltyData(BaseModelSchema):
    id: str = Field(title="Идентификатор")
    value: str = Field(title="Наименование")


class TradeTurnoverRowData(BaseModelSchema):
    """No description"""

    type_penalty: TypePenaltyData = Field(description="Тип штрафа")
    min_standard: int | float = Field(description=" ")
    max_standard: int | float = Field(description=" ")
    standard_size: int | float = Field(description=" ")
    max_permissible: int | float = Field(description=" ")
    base: str = Field(description="База")
    unit: str = Field(description="ед. измерения")
    penalty: str = Field(description="Штраф")


class TradeTurnoverData(BaseModelSchema):
    data: List[TradeTurnoverRowData] = Field(description="Данные отчета")
