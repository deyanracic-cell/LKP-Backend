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


class TradeTurnoverItemData(BaseModelSchema):
    id: str = Field(title="Идентификатор записи")
    month: str = Field(title="Месяц")
    turnover: float = Field(title="Товарооборот")
    year: str = Field(title="Год")


class TradeTurnoverData(BaseModelSchema):
    data: List[TradeTurnoverItemData] = Field(title="Список данных по товарообороту")
