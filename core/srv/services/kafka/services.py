import abc
import dataclasses
from loguru import logger

from core.srv.services.core.services import BaseService
from core.srv.services.kafka.consumer import KafkaConsumer
from core.srv.services.kafka.schemas.messages import KafkaMessageData
from core.srv.services.loggers import services_pipeline_logger


class AbstractKafka(abc.ABC):
    @abc.abstractmethod
    async def get_messages(self):
        """
        Импортировать данные из Кафки
        """


@dataclasses.dataclass
class KafkaService(BaseService, AbstractKafka):
    """
    Сервис для работы с шиной Kafka
    """
    _consumer: KafkaConsumer

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_messages(self) -> [KafkaMessageData]:

        self.app_logger.logger.debug('Загружаем данные из Кафки...')

        return self._consumer.get_messages()
