from typing import Any, List

from pydantic import Field

from core.base.schemas.core import BaseModelSchema


class PoliticsData(BaseModelSchema):
    """Данные политик компании для фронтенда."""

    title: str = Field(description="Заголовок политики")
    innerHTML: str = Field(description="HTML контент политики")
    attachments: List[Any] = Field(default_factory=list, description="Список вложений")

    class Config:
        from_attributes = True
