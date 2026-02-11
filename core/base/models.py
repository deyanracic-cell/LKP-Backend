from datetime import datetime
from typing import Any, Dict, List, Optional

from odmantic import EmbeddedModel, Field, Model


class UserSendedSmsResult(Model):
    phone: str
    code: str
    sended: Optional[bool] = False
    text: Optional[str] = ""
    date: datetime


class SendedSms(Model):
    phone: str
    date: datetime


class Legitimacy(Model):
    """
    Модель статей легитимности

    Attachments хранятся как список словарей с ключами:
    - file_url: str - URL файла
    - file_name: str - оригинальное имя файла
    - uploaded_at: str - дата загрузки (ISO format)
    - file_size: int - размер файла в байтах
    - content_type: str - MIME-тип файла
    """

    name: str
    innerHTML: str = ""
    priority: int = 1
    date: datetime
    enabled: Optional[bool] = True
    file_path: Optional[str] = ""
    attachments: Optional[List[Dict[str, Any]]] = []


class Politics(Model):
    """
    Модель политик компании.

    Attachments хранятся как список словарей с ключами:
    - file_url: str - URL файла
    - file_name: str - оригинальное имя файла
    - uploaded_at: str - дата загрузки (ISO format)
    - file_size: int - размер файла в байтах
    - content_type: str - MIME-тип файла
    """

    title: str
    innerHTML: str = ""
    date: datetime
    enabled: Optional[bool] = True
    attachments: Optional[List[Dict[str, Any]]] = []


class AbstractTaskData(EmbeddedModel):
    pass


class AbstractTask(Model):
    name: str
    priority: int
    data: AbstractTaskData


class ExternalCredentials(Model):
    """Учетные данные внешних API-сервисов (DaData, Diadoc)."""

    token_dadata: Optional[str] = ""
    diadoc_client_id: Optional[str] = ""
    diadoc_login: Optional[str] = ""
    diadoc_password: Optional[str] = ""
    diadoc_my_box_id: Optional[str] = ""
    updated_at: datetime = Field(default_factory=datetime.now)

    model_config = {"collection": "external_credentials"}
