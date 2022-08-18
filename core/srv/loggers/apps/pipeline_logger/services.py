import abc
import dataclasses
from typing import Union, List, Type, Iterable

from dependency_injector.providers import Factory

from core.srv.loggers.apps.pipeline_logger.exceptions import DuplicateHandlerAddingException
from core.srv.loggers.handlers.core.handler import BaseHandler
from core.srv.loggers.loggers import AppLogger


@dataclasses.dataclass
class AbstractPipelineLoggerService(abc.ABC):
    _app_logger_factory: Factory

    def _create_app_logger(self) -> AppLogger:
        return self._app_logger_factory()

    def _create_handler(self, handler_type: Type[BaseHandler], **kwargs):
        return handler_type(app_logger=self._create_app_logger(), **kwargs)  # type: ignore


@dataclasses.dataclass
class PipelineLoggerService(AbstractPipelineLoggerService):
    """
    Сервис pipeline-логгера
    """

    app_logger: AppLogger
    handlers: List[BaseHandler] = dataclasses.field(default_factory=list)

    def _is_handler_exists(self, handler_type: Type[BaseHandler]) -> bool:
        return bool(list(filter(lambda handler: handler.__class__ is handler_type, self.handlers)))

    def _check_handler(self, handler_type: Type[BaseHandler]):
        if self._is_handler_exists(handler_type):
            raise DuplicateHandlerAddingException("Данный обработчик уже был добавлен")

    def add_handler(self, handler_type: Type[BaseHandler], **handler_attrs):
        """
        Добавить обработчик

        :param handler_type: класс добавляемого обработчика
        :type handler_attrs: дополнительные атрибуты обработчика (передаются в конструктор обработчика)
        :return:
        :raises DuplicateHandlerAddingException: если сервис уже содержит добавляемый обработчик
        """
        self._check_handler(handler_type)
        self.handlers.append(self._create_handler(handler_type, **handler_attrs))

    def add_many_handlers(self, handler_types: Iterable[Type[BaseHandler]]):
        """
        Добавить несколько обработчиков

        :param handler_types: множество классов обработчиков
        :return:
        :raises DuplicateHandlerAddingException: если сервис уже содержит добавляемый обработчик
        """
        self.handlers.extend([self._create_handler(handler_type) for handler_type in handler_types])

    def onerror(self, message: Union[BaseException, str]):
        """
        Функция обработки ошибки/исключения через pipeline

        Используется в декораторе логуру @logger.catch(onerror=...)

        :param message: ошибка/исключение
        :return:
        """
        for handler in self.handlers:
            handler(message)
