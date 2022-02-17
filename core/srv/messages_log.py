import abc
import os
from typing import Any, Dict
from loguru import logger
from core.srv.config import LOGS_DIR


class AbstractLogger(abc.ABC):
    @abc.abstractmethod
    async def info(self, **kwargs: Any):
        pass

    @abc.abstractmethod
    def error(self, **kwargs: Any):
        pass


class MessagesLog(AbstractLogger):
    _instance = None
    _my_logger = None
    _extra = {'client': '', 'user': '', 'method': '', 'path': '', 'code': '', 'duration': 0}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MessagesLog, cls).__new__(cls)

            logger.add(os.path.join(LOGS_DIR, 'messages_log.csv'),
                       filter=lambda record: record["extra"].get("messages_log") == "1",
                       format="{time}, {level}, {message}",
                       rotation='00:00',
                       compression='zip',
                       enqueue=True)
            cls._my_logger = logger.bind(message='')

        return cls._instance

    def info(self, **kwargs: Any):
        log_bind = self._my_logger.bind(**kwargs, messages_log='1')
        log_bind.info(kwargs.get('message'), **self._extra)

    def error(self, **kwargs: Any):
        log_bind = self._my_logger.bind(**kwargs, messages_log='1')
        log_bind.error(kwargs.get('message'), **self._extra)





