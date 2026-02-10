"""Модели для логирования обмена с CorePortal."""

from datetime import datetime
from typing import Any, Dict, Optional

from odmantic import Field, Model, ObjectId


class CorePortalLog(Model):
    """Лог запросов/ответов CorePortal API."""

    user_id: Optional[str] = Field(default=None, description="Login пользователя")
    customer_id: Optional[ObjectId] = Field(default=None, description="ID контрагента")

    created_at: datetime = Field(default_factory=datetime.utcnow, description="Дата создания")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Дата обновления")
    next_retry_at: Optional[datetime] = Field(default=None, description="Время следующей попытки")
    processed_at: Optional[datetime] = Field(default=None, description="Время обработки")

    user_name: Optional[str] = Field(default=None, description="ФИО пользователя")
    user_email: Optional[str] = Field(default=None, description="Email пользователя")
    user_phone: Optional[str] = Field(default=None, description="Телефон пользователя")

    customer_name: Optional[str] = Field(default=None, description="Наименование КА")
    customer_inn: Optional[str] = Field(default=None, description="ИНН КА")

    request_type: str = Field(description="Тип запроса: account/form")
    http_method: str = Field(description="HTTP метод: POST/PUT/DELETE")
    endpoint: str = Field(description="API endpoint")
    payload: Dict[str, Any] = Field(default_factory=dict, description="Тело запроса")

    response_code: Optional[int] = Field(default=None, description="HTTP код ответа")
    response_message: Optional[str] = Field(default=None, description="Сообщение ответа")
    response_body: Optional[Dict[str, Any]] = Field(default=None, description="Тело ответа")

    status: str = Field(
        default="pending",
        description="Статус: pending/processing/success/failed/retrying",
    )
    retry_count: int = Field(default=0, description="Количество попыток")
    max_retries: int = Field(default=5, description="Максимум попыток")

    error_message: Optional[str] = Field(default=None, description="Детали ошибки")
    correlation_id: str = Field(description="Уникальный ID запроса")

    model_config = {
        "collection": "corportal_log",
    }
