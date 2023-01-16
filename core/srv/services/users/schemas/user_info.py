from datetime import datetime
from typing import Optional, List

from odmantic import EmbeddedModel

from core.api.apps.auth.v1.models import User
from core.base.models.loyality import UserSendedSmsResult


class SendedSmsInfo(EmbeddedModel):
    amount: Optional[int]
    last_date: Optional[datetime]
    last_success: Optional[bool]
    last_message: Optional[str]
    sended_sms: Optional[List[UserSendedSmsResult]]


class UserInfoData(User):
    date_creation: Optional[datetime]
    date_registration: Optional[datetime]
    balance: Optional[str]
    sms_info: Optional[SendedSmsInfo]
