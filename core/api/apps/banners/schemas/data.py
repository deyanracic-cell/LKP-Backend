from typing import Optional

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
