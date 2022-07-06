import abc
import dataclasses
from loguru import logger

from core.srv.services.core.services import BaseService
from core.srv.services.loggers import services_pipeline_logger


class AbstractKafka(abc.ABC):
    @abc.abstractmethod
    async def get(self):
        """
        Импортировать данные из Кафки
        """


@dataclasses.dataclass
class KafkaService(BaseService, AbstractKafka):
    """
    Сервис для работы с шиной Kafka
    """

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get(self):

        self.app_logger.logger.debug('Загружаем данные из Кафки...')
