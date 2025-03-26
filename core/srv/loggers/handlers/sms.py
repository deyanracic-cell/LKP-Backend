import dataclasses
from typing import Iterable, Optional, Union

from celery import shared_task
from loguru import logger

from core.srv.api import sms
from core.srv.loggers.handlers.core.handler import BaseHandler
from core.srv.utils.server import is_production


@dataclasses.dataclass
class SmsNotificationHandler(BaseHandler):
    """
    Обработчик смс уведомления об ошибке
    """

    phones: Iterable[str]
    name: Optional[str] = None

    @staticmethod
    @shared_task
    def send_sms_task(phone: str, message: str):
        response = sms.just_send_sms(phone, message)
        if response.status_code != 200:
            logger.error(f"Не удалось отправить смс на номер {phone}")

    def send_sms_on_error(self, message: Union[BaseException, str]):
        self.app_logger.logger.info("Начало отправки смс сообщений об ошибке")

        if not is_production():
            self.app_logger.logger.warning("Отправка смс сообщений отменена, т.к. это не production сервер")
            return

        if isinstance(message, BaseException):
            message = str(message)

        if self.name:
            message = f"{self.name}: {message}"

        for phone in self.phones:
            self.send_sms_task.delay(phone=phone, message=message)
        self.app_logger.logger.info("Отправка смс сообщений об ошибке завершена")

    def execute(self, message: Union[BaseException, str]):
        self.send_sms_on_error(message)
