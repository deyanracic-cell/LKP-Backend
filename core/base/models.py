from datetime import datetime
from typing import Optional
from odmantic import Model, EmbeddedModel
from pydantic import BaseModel


class UserSendedSmsResult(Model):
    phone: str
    code: str
    sended: Optional[bool] = False
    text: Optional[str] = ''
    date: datetime


class Legitimacy(Model):
    name: str
    innerHTML: str = ''
    priority: int = 1
    date: datetime
    enabled: Optional[bool] = True


class AbstractTaskData(BaseModel):
    pass


class AbstractTask(Model):
    name: str
    priority: int
    data: AbstractTaskData


class Task(Model):
    name: str
    pass
