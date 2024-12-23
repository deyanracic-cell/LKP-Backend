import abc
from typing import List

from core.api.apps.notifications.exceptions import NotificationException
from core.api.apps.notifications.models import Notifications
from core.api.apps.notifications.schemas.data import NotificationData
from core.api.apps.notifications.schemas.body import NotificationUpdateBody
from core.srv.db.mongodb import engine
from core.api.apps.auth.models import User
from odmantic import ObjectId


class AbstractNotifications(abc.ABC):

    @abc.abstractmethod
    async def get_notifications(self, user: User, page_num: int, page_size: int, is_read: bool) -> List[Notifications]:
        """Метод для получения списка сообщений"""

    @abc.abstractmethod
    async def set_all_read(self, user: User) -> None:
        """Отметить все прочитанным"""

    @abc.abstractmethod
    async def set_notification(self, user: User, id: str, body: NotificationUpdateBody):
        """Обновить нотификацию"""


class NotificationsService(AbstractNotifications):

    async def get_notifications(self, user: User, page_num=1, page_size=20, is_read=False):

        skip = (page_num - 1) * page_size
        data = await engine.find(Notifications,
                                 Notifications.user_login == user.login,
                                 Notifications.is_read == is_read,
                                 limit=page_size,
                                 skip=skip)

        return [
            NotificationData(**record.model_dump())
            for record in data
        ]

    async def set_all_read(self, user: User):
        data = await engine.find(Notifications,
                                 Notifications.user_login == user.login,
                                 Notifications.is_read == False)
        for record in data:
            record.is_read = True
            await engine.save(record)

    async def set_notification(self, user: User, id: str, body: NotificationUpdateBody):
        record = await engine.find_one(Notifications,
                                 Notifications.user_login == user.login,
                                 Notifications.id == ObjectId(id))
        if record:
            if record.is_read != body.is_read:
                record.is_read = body.is_read
                await engine.save(record)
        else:
            raise NotificationException('Уведомление не найдено')
