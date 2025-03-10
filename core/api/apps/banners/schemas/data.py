from typing import List, Optional

from pydantic import Field

from core.base.schemas.core import BaseModelSchema


class BannerData(BaseModelSchema):
    id: Optional[str] = Field(description="id")
    name: Optional[str] = Field(description="название")
    background: Optional[str] = Field(description="фон")
    title: Optional[str] = Field(description="заголовок")
    enabled: Optional[bool] = Field(description="активность")
    priority: Optional[int] = Field(description="приоритет")
    innerHTML: Optional[str] = Field(description="содержимое")

    class Config:
        from_attributes = True


class TypePenaltyData(BaseModelSchema):
    id: str = Field(title="Идентификатор")
    value: str = Field(title="Наименование")


class TradeTurnoverRowData(BaseModelSchema):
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
