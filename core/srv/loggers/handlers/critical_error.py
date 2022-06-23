import dataclasses
from typing import Union

from core.srv.loggers.handlers.core.handler import BaseHandler


@dataclasses.dataclass
class CriticalErrorLoggingHandler(BaseHandler):
    """
    Обработчик для логирования критической ошибки
    """

    def execute(self, error: Union[BaseException, str]):
        if isinstance(error, BaseException):
            self.app_logger.logger.exception(error)
        else:
            self.app_logger.logger.critical(error)
