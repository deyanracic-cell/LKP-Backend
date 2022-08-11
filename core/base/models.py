from datetime import datetime
from typing import Optional
from odmantic import Model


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


class AbstractTaskData(Model):
    pass


class Task(Model):
    name: str
    priority: int
    data: Optional[AbstractTaskData]
