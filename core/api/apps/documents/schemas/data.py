from typing import Any, List, Optional

from pydantic import Field

from core.base.schemas.core import BaseModelSchema


class DocumentData(BaseModelSchema):
    title: Optional[str] = Field(description="Заголовок документа")
    innerHTML: Optional[str] = Field(description="HTML документа")
    attachments: List[Any] = Field(default_factory=list, description="Список вложений")
