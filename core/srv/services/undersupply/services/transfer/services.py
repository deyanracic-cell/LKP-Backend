import abc
import dataclasses
from loguru import logger

from core.srv.db.repositories.order_hystory import OrderHistoryMongoRepository
from core.srv.services.core.services import BaseService
from core.srv.services.loggers import services_pipeline_logger


class AbstractOrderHistoryTransfer(abc.ABC):
    _order_history_repository: OrderHistoryMongoRepository

    @abc.abstractmethod
    async def import_order_history_in_db(self):
        """
        Импортировать историю заказов из ЛКП
        """


@dataclasses.dataclass
class OrderHistoryTransferService(BaseService, AbstractOrderHistoryTransfer):
    """
    Сервис для импорта истории заказов из Kafka
    """

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def import_order_history_in_db(self):

        self.app_logger.logger.debug('Загружаем данные из Кафки...')
