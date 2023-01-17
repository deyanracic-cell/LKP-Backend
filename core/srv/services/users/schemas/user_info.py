from datetime import datetime
from typing import Optional, List

from odmantic import EmbeddedModel

from core.api.apps.auth.models import User
from core.base.models import UserSendedSmsResult


class SendedSmsInfo(EmbeddedModel):
    amount: Optional[int]
    last_date: Optional[datetime]
    last_success: Optional[bool]
    last_message: Optional[str]
    sended_sms: Optional[List[UserSendedSmsResult]]


class UserInfoData(User):
    date_creation: Optional[datetime]
    date_registration: Optional[datetime]
    sms_info: Optional[SendedSmsInfo]
