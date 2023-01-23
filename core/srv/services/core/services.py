import abc
import dataclasses

from core.srv.loggers.loggers import AppLogger
from core.srv.loggers.mixins import AppLoggingMixin


@dataclasses.dataclass
class BaseService(AppLoggingMixin, metaclass=abc.ABCMeta):
    app_logger: AppLogger


@dataclasses.dataclass
class BaseServiceNoLogging(abc.ABC):
    app_logger: AppLogger
