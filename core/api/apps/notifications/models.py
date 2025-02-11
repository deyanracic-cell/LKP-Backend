from datetime import datetime
from typing import Optional

from odmantic import Field, Model


class Notifications(Model):
    user_login: str = Field(description="Идентификатор/логин пользователя")
    created_at: datetime = Field(default_factory=datetime.now, description="Дата создания")
    is_read: bool = Field(default=False, description="Флаг прочтенного")
    title: str = Field(description="Заголовок")
    message: str = Field(description="Содержание сообщения")
    url: Optional[str] = Field(default=None, description="Ссылка на страницу")
