import time
from contextlib import contextmanager
from enum import IntEnum
from typing import Optional, ContextManager

import loguru
from loguru._logger import Logger

from core.srv.loggers.exceptions import ShadowingLoggerRequiredFieldsException


class ContextLoggerMode(IntEnum):
    SET = 0
    UPDATE = 1


class ContextLogger:
    """
    Логгер с контекстом

    Напрямую с этим логгером НЕ НУЖНО работать. Взаимодействовать с ним нужно только через `AppLogger`
    """

    def __init__(self,
                 logger: Logger,
                 context: Optional[dict] = None,
                 *,
                 mode: ContextLoggerMode = ContextLoggerMode.SET,
                 use_duration: bool = False):
        """
        :param logger: логгер loguru
        :param context: контекст для логгера
        :param mode: способ задания контекста в логгер
        :param use_duration: использовать замер времени
        """

        self.logger = logger
        self.context = context or {}
        self.mode = mode
        self.start_time = time.time()

        if self.mode is ContextLoggerMode.SET:
            self.logger = self.logger.bind(context=self.context)
        elif self.mode is ContextLoggerMode.UPDATE:
            self.logger = self.logger.bind(context={**self.logger._options[-1]["context"], **self.context})

        if use_duration:
            self.logger = self.logger.patch(self.__logger_patch_duration)

    def __logger_patch_duration(self, record):
        record["extra"].update(duration=round(time.time() - self.start_time, 3))

    def reset_duration(self):
        """Сбросить время выполнения"""
        self.start_time = time.time()


class AppLogger:
    """
    Базовый логгер приложения

    Этот логгер используется для больших приложений, которые нужно однозначно различать друг от друга.
    А также в нем реализованы все методы для удобной работы с контекстом и логирования с замером времени выполнения

    Основные параметры, которыми оперирует логгер:
    - name - имя логгера
    - duration - время выполнения (нельзя задать напрямую)
    - context - контекст

    При необходимости можно задавать дополнительные поля, но не перетирать эти 3 обязательных поля.

    P.S.:
        К примеру в новом процессинге я передаю в конструктор в kwargs дополнительное поле is_proc=True,
         чтобы можно было однозначно идентифицировать запись лога в фильтрующей функции в logger.add(..., filter=...).
    """

    __default_required_fields = ("name", "duration", "context")

    def __init__(self, name: str, context: Optional[dict] = None, **kwargs):
        """
        :param name: название логера
        :param context: контекст по умолчанию
        :param kwargs: дополнительные поля логгера
        :raises ShadowingLoggerRequiredFieldsException: если ключи дополнительных полей kwargs совпадают с
         дефолтными полями логгера
        """
        self.name: str = name
        self.initial_context: dict = context or {}
        params = self._get_logger_params(name=name, **kwargs)
        logger = loguru.logger.bind(**params)
        self.context_logger = ContextLogger(logger=logger, context=self.initial_context)

    def _get_logger_params(self, name, **kwargs) -> dict:
        if any([field in kwargs for field in self.__default_required_fields]):
            raise ShadowingLoggerRequiredFieldsException
        return dict(name=name, duration=-1, context={}, **kwargs)

    @property
    def logger(self) -> Logger:
        """Логгер логуру"""
        return self.context_logger.logger

    @contextmanager
    def contextualize(self, context: Optional[dict] = None, *, use_duration: bool = False) -> ContextManager[ContextLogger]:
        """
        Возвращает логгер с контекстом основного логгера, обновленного данными из переданного параметра `context`.
        Этот логгер действует только в блоке with

        :param context: данные для контекста
        :param use_duration: использовать подсчет времени выполнения кода
        :return:
        """
        if context is None:
            context = {}

        context_logger = ContextLogger(logger=self.logger, context=context,
                                       mode=ContextLoggerMode.UPDATE, use_duration=use_duration)
        yield context_logger
        del context_logger

    @contextmanager
    def contextualize_rewrite(self, context: Optional[dict] = None, *, use_duration: bool = False) -> ContextManager[ContextLogger]:
        """
        Возвращает логгер с контекстом из переданного параметра `context`. Контекст основного логгера игнорируется.
        Этот логгер действует только в блоке with

        :param context: данные для контекста
        :param use_duration: использовать подсчет времени выполнения кода
        :return:
        """
        if context is None:
            context = {}

        context_logger = ContextLogger(logger=self.logger, context=context,
                                       mode=ContextLoggerMode.SET, use_duration=use_duration)
        yield context_logger
        del context_logger

    def set_context(self, context: dict) -> 'AppLogger':
        """
        Задать контекст для логера.
        Текущий контекст логгера удаляется и заменяется данными из `context`
        """
        self.context_logger = ContextLogger(logger=self.logger, context=context, mode=ContextLoggerMode.SET)
        return self

    def update_context(self, context: dict) -> 'AppLogger':
        """
        Дополнить контекст логера.
        Текущий контекст логгера дополняется данными из `context`.
        При совпадении ключей, данные затираются.
        """
        self.context_logger = ContextLogger(logger=self.logger, context=context, mode=ContextLoggerMode.UPDATE)
        return self
