from datetime import datetime
from typing import Optional

from odmantic import EmbeddedModel, Model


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
    name: str
    innerHTML: str = ""
    priority: int = 1
    date: datetime
    enabled: Optional[bool] = True
    file_path: Optional[str] = ""


class AbstractTaskData(EmbeddedModel):
    pass


class AbstractTask(Model):
    name: str
    priority: int
    data: AbstractTaskData
