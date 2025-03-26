import abc
import dataclasses
import json
from typing import List

from loguru import logger

from core.api.apps.wares.exceptions import WaresException
from core.api.apps.wares.models import WaresGroup
from core.api.apps.wares.schemas.data import ApplicationsData, Value
from core.api.apps.wares.schemas.messages import WaresGroupsKafkaMessageData
from core.srv.config import LKP_1C_URL
from core.srv.db.repositories.wares_group import WaresGroupMongoRepository
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult
from core.srv.services.core.services import BaseService
from core.srv.services.kafka.services import AbstractKafka
from core.srv.services.loggers import services_pipeline_logger


class AbstractWares(abc.ABC):
    __client1C: AbstractClient1c

    @abc.abstractmethod
    async def get_applications(
        self,
        supplier_id: str,
        wares_group: str = None,
        author_me: bool = None,
        date_from: str = None,
        date_to: str = None,
    ) -> List[ApplicationsData]:
        """Метод для получения списка заявок на формирование номенклатуры"""

    @abc.abstractmethod
    async def get_wares_groups(self, supplier_id: str) -> List[Value]:
        """Метод для получения списка заявок на формирование номенклатуры"""


class WaresService(AbstractWares):

    def __init__(self, client1c_container):
        self.__client1C = client1c_container.service()

    @staticmethod
    def _add_parameter(name: str, value, params):
        if value:
            params[name] = value
        return params

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code == 400:
            raise WaresException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise WaresException(*content.get("messages"))

    async def get_applications(self, supplier_id, wares_group=None, author_me=None, date_from=None, date_to=None):
        params = {}
        params = self._add_parameter("waresGroup", wares_group, params)
        params = self._add_parameter("dateFrom", date_from, params)
        params = self._add_parameter("dateTo", date_to, params)
        params["authorMe"] = int(author_me)
        url = f"{LKP_1C_URL}wares/applications/{supplier_id}/"
        content = await self.__client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get("data")

    async def get_wares_groups(self, supplier_id):
        url = f"{LKP_1C_URL}wares/waresGroups/{supplier_id}/"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")


@dataclasses.dataclass
class AbstractLoadWaresGroupsService(abc.ABC):
    _kafka: AbstractKafka
    _wares_group_repository: WaresGroupMongoRepository

    @abc.abstractmethod
    async def load_wares_group_from_kafka(self):
        """
        Импортировать отсрочки сегментов из ЛКП
        """
        pass

    async def prepare_message(self, message: List[WaresGroupsKafkaMessageData]) -> List[WaresGroup]:
        """
        Распарсить сообщение
        """
        pass

    @abc.abstractmethod
    async def save_wares_group_to_repository(self, message: WaresGroup):
        """
        Сохранить отсрочки сегментов из ЛКП в БД
        """
        pass


@dataclasses.dataclass()
class LoadWaresGroupsService(BaseService, AbstractLoadWaresGroupsService):
    """
    Сервис для импорта WaresGroups из Kafka
    """

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def load_wares_group_from_kafka(self):
        self.app_logger.logger.debug("Загружаем данные из Кафки: WaresGroup")

        async for kafka_message in self._kafka.get_messages():
            try:
                prepared_data = await self.prepare_message(kafka_message)
                await self.save_wares_group_to_repository(prepared_data)
            except WaresException as e:
                self.app_logger.logger.error(f"Ошибка обработки Kafka сообщения: {e}")

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def prepare_message(self, message: WaresGroupsKafkaMessageData) -> WaresGroup:
        return WaresGroup(
            segment_id=message.segment.id,
            name=message.segment.name,
            number=message.segment.number,
            code=message.segment.code if message.segment.code is not None else 0,  # Заполняем 0, если код отсутствует
            deferral=message.deferral,
        )

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def save_wares_group_to_repository(self, message: WaresGroup):
        self.app_logger.logger.debug(f"Обрабатываем сообщение: {message}")

        wares_group = await self._wares_group_repository.save(message)

        if wares_group:
            self.app_logger.logger.info(f"Сохранена группа товаров: {wares_group}")
        else:
            self.app_logger.logger.warning("Группа товаров уже существует или не сохранена")
