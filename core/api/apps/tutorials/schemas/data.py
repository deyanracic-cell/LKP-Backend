from typing import Optional

from pydantic import Field

from core.base.schemas.core import BaseModelSchema


class TutorialsData(BaseModelSchema):
    id: Optional[str] = Field(description="id")
    title: Optional[str] = Field(description="название")
    url: Optional[str] = Field(description="ссылка")

    class Config:
        from_attributes = True
