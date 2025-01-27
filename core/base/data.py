from typing import Optional

from pydantic import Field

from core.base.schemas.odm.core import BaseModelSchemaODM


class ObjectData(BaseModelSchemaODM):
    id: Optional[str | int] = Field("", description="Идентификатор")
    value: Optional[str] = Field("", description="Наименование")
