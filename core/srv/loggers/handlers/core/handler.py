import abc
import dataclasses

from core.srv.loggers.loggers import AppLogger


@dataclasses.dataclass
class BaseHandler(abc.ABC):

    app_logger: AppLogger

    @abc.abstractmethod
    def execute(self, *args, **kwargs):
        pass

    def __call__(self, *args, **kwargs):
        self.execute(*args, **kwargs)
