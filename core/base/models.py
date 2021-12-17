from datetime import datetime
from typing import List, Optional, Union
from odmantic import Field, Model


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


class Suppliers(Model):
    full_name: str
    email: str
    password: str
    counterparty_code: int
    upload_to_1c: bool
