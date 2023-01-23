import abc
import inspect

from core.srv.loggers.loggers import AppLogger


class AbstractLoggingMixin:
    """Абстрактный логгер mixin"""

    @staticmethod
    @abc.abstractmethod
    def _get_logger(this) -> AppLogger:
        pass

    @staticmethod
    def _get_log_called_message(func) -> str:
        if func.__doc__ is None:
            doc_string = "NO_DOCS"
        else:
            doc_string = func.__doc__.strip().splitlines()[0]

        return f"Called {func.__qualname__}: {doc_string}"

    @classmethod
    def _logging_decorator(cls, func):
        def wrapper(*args, **kwargs):
            this = func.__self__
            app_logger = cls._get_logger(this)

            with app_logger.contextualize(dict(module=f"{func.__module__}.{func.__qualname__}",
                                               args=str(args),
                                               kwargs=str(kwargs))) as cl:
                cl.logger.trace(cls._get_log_called_message(func))

                result = func(*args, **kwargs)

            return result

        return wrapper

    def __new__(cls, *args, **kwargs):
        clazz = super().__new__(cls)

        for attr_name in list(filter(lambda attr_: not attr_.startswith("_"), dir(clazz))):
            attr = getattr(clazz, attr_name)
            if inspect.ismethod(attr):
                setattr(clazz, attr_name, cls._logging_decorator(attr))

        return clazz


class AppLoggingMixin(AbstractLoggingMixin):
    """Логгер миксин для классов с логером в атрибуте 'app_logger'"""

    @staticmethod
    def _get_logger(this) -> AppLogger:
        return this.app_logger


class LoggingMixin(AbstractLoggingMixin):
    """Логгер миксин для классов, не содержащих в себе логгер"""
    app_logger = AppLogger(name="LoggingMixinLogger")

    @staticmethod
    def _get_logger(this) -> AppLogger:
        return LoggingMixin.app_logger
