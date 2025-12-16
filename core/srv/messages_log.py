import abc
from typing import Any

from loguru import logger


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
    _extra = {"user": "", "method": ""}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MessagesLog, cls).__new__(cls)

            # File logging disabled - using stdout/stderr only
            # logger.add(
            #     os.path.join(LOGS_DIR, "messages_log.csv"),
            #     filter=lambda record: record["extra"].get("messages_log") == "1",
            #     format="{time}, {level}, {message}, {extra[user]}, {extra[method]}",
            #     rotation="00:00",
            #     compression="zip",
            #     enqueue=True,
            # )
            cls._my_logger = logger.bind(user="", method="")

        return cls._instance

    @staticmethod
    def _message_normalize(message: str):
        return message.replace("{", "<").replace("}", ">")

    def info(self, **kwargs: Any):
        log_bind = self._my_logger.bind(**kwargs, messages_log="1")
        log_bind.info(self._message_normalize(kwargs.get("message")), **self._extra)

    def error(self, **kwargs: Any):

        log_bind = self._my_logger.bind(**kwargs, messages_log="1")
        log_bind.error(self._message_normalize(kwargs.get("message")))
