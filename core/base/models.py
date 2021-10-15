from datetime import datetime
from typing import List, Optional, Union
from odmantic import Field, Model

class UserSendedSmsResult(Model):
    phone: str
    code: str
    sended: Optional[bool] = False
    text: Optional[str] = ''
    date: datetime