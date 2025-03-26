from datetime import datetime
from typing import Optional, Union

from odmantic import ObjectId
from pydantic import Field

from core.base.schemas.core import BaseModelSchema


class NotificationData(BaseModelSchema):
    id: Union[str, ObjectId]
    created_at: Optional[datetime] = Field(default=None, description="Дата создания")
    is_read: Optional[bool] = Field(default=False, description="Флаг прочтенного")
    title: str = Field(description="Заголовок")
    message: str = Field(description="Содержание сообщения")
    url: Optional[str] = Field(default=None, description="Ссылка на страницу")
