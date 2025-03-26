from typing import Optional

from pydantic import Field

from core.base.schemas.core import BaseModelSchema


class InstructionData(BaseModelSchema):
    path: Optional[str] = Field(description="Путь к инструкции")
    router: Optional[str] = Field(description="Название роута")

    class Config:
        from_attributes = True
