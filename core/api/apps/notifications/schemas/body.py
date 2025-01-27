from typing import Optional

from pydantic import Field

from core.base.schemas.core import BaseModelSchema


class NotificationUpdateBody(BaseModelSchema):
    is_read: Optional[bool] = Field(default=False, description="Флаг прочтенного")


class NotificationCreateBody(BaseModelSchema):
    title: str = Field(description="Заголовок")
    message: str = Field(description="Содержание сообщения")
    url: Optional[str] = Field(default=None, description="Ссылка на страницу")
