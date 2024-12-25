from typing import List

from core.base.schemas.responses import SuccessResponseData
from core.api.apps.notifications.schemas.data import NotificationData


class NotificationListResponseData(SuccessResponseData):
    data: List[NotificationData]
    count_unread: int
    count_all: int