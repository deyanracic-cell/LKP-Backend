from typing import Any
from loguru import logger
from core.srv.config import ROOT_DIR


class MessagesLog:
    _instance = None
    _my_logger = None
    _extra = {'client': '', 'user': '', 'method': '', 'definition': '', 'path': '', 'code': '', 'duration': 0}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MessagesLog, cls).__new__(cls)
            logger.add(f'{ROOT_DIR}/logs/messages_log.csv',
                       filter=lambda record: record['extra'].get('messages_log') == '1',
                       format="'{time}, {level}, {extra[definition]}, {message}",
                       rotation='00:00',
                       compression='zip',
                       enqueue=True)
            cls._my_logger = logger.bind(definition='',  message='')

        return cls._instance

    def info(self, **kwargs: Any):
        log_bind = self._my_logger.bind(**kwargs, messages_log='1')
        _extra = self._extra.copy()
        _extra['definitions'] = kwargs.get('definitions')
        log_bind.info(kwargs.get('message'), **_extra)

    def error(self, **kwargs: Any):
        log_bind = self._my_logger.bind(**kwargs, messages_log='1')
        _extra = self._extra.copy()
        _extra['definition'] = kwargs.get('definition')
        log_bind.error(kwargs.get('message'), **_extra)




