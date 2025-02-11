from typing import List

from core.api.apps.notifications.schemas.data import NotificationData
from core.base.schemas.responses import SuccessResponseData


class NotificationListResponseData(SuccessResponseData):
    data: List[NotificationData]
    count_unread: int
    count_all: int
