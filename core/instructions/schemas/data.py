import datetime
from typing import Optional
from pydantic import Field
from core.base.schemas.core import BaseModelSchema


class InstructionData(BaseModelSchema):
    title: Optional[str] = Field(description="Заголовок документа")
    innerHTML: Optional[str] = Field(description="HTML документа")
