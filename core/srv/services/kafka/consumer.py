import abc
import dataclasses
from typing import List
from loguru import logger

from core.srv.services.core.services import BaseService
from core.srv.services.kafka.exceptions import GetMessagesKafkaException
from core.srv.services.kafka.schemas.messages import KafkaMessages, KafkaMessage, KafkaMessageData
from core.srv.services.loggers import services_pipeline_logger


class AbstractKafkaConsumer(abc.ABC):
    @abc.abstractmethod
    async def get_messages(self):
        """
        Загрузка сообщений через консюмер Кафки
        """


@dataclasses.dataclass
class ConsumerConfiguration:
    bootstrap_servers: str
    user: str
    password: str


@dataclasses.dataclass
class KafkaConsumerService(BaseService, AbstractKafkaConsumer):
    _id: str
    _token: str
    _configuration: ConsumerConfiguration
    _model: KafkaMessageData

    async def _create(self):
        # Запрос на создание консюмера
        self._id = ''
        self._token = ''
        self._model = KafkaMessageData

    async def _next(self) -> KafkaMessage:
        yield KafkaMessage(Key='_key_1', IsPartitionEOF=False, Value="""
        {
            "rows": [
                {
                    "store": "Самбери 22",
                    "item": "Напиток пив б/алк ЭССА ананас/грейпфр 0,45л ж/б",
                    "itemCode": 471946,
                    "order": "0200998b-b63d-11ec-813c-005056911f21",
                    "orderNumber": "F2200016570",
                    "orderDate": "2022-04-05T15:00:00",
                    "supplier": "Компания Арсенал ООО (быв Арсенал ООО)",
                    "supplierCode": 11483,
                    "quantityOrdered": 48,
                    "sumOrdered": 2472.48,
                    "quantityUnderdelivery": 48,
                    "sumUnderdelivery": 2472.48,
                    "orderStatus": "ОжидаетсяПриход",
                    "receiptDate": "2022-04-06T00:00:00",
                    "numberTtn": "",
                    "documentDate": "",
                    "reason": "",
                    "supplierComment": "",
                    "managerComment": "",
                    "segment": "280 ПИВО, НАПИТКИ СЛАБОАЛКОГОЛЬНЫЕ",
                    "category": "ПИВО БЕЗАЛКОГОЛЬНОЕ",
                    "family": "ПИВО БЕЗАЛКОГОЛЬНОЕ РОССИЯ",
                    "producer": "Сан ИнБев напитки",
                    "format": "Гипермаркет Хабаровск",
                    "city": "Хабаровск"
                },
                {
                    "store": "Самбери 22",
                    "item": "Напиток пив б/алк ЭССА ананас/грейпфр 0,45л ж/б",
                    "itemCode": 471946,
                    "order": "0200998b-b63d-11ec-813c-005056911f21",
                    "orderNumber": "F2200016570",
                    "orderDate": "2022-04-05T15:00:00",
                    "supplier": "Компания Арсенал ООО (быв Арсенал ООО)",
                    "supplierCode": 11483,
                    "quantityOrdered": 48,
                    "sumOrdered": 2472.48,
                    "quantityUnderdelivery": 48,
                    "sumUnderdelivery": 2472.48,
                    "orderStatus": "Недопоставка",
                    "receiptDate": "2022-04-06T00:00:00",
                    "numberTtn": "",
                    "documentDate": "",
                    "reason": "",
                    "supplierComment": "",
                    "managerComment": "",
                    "segment": "280 ПИВО, НАПИТКИ СЛАБОАЛКОГОЛЬНЫЕ",
                    "category": "ПИВО БЕЗАЛКОГОЛЬНОЕ",
                    "family": "ПИВО БЕЗАЛКОГОЛЬНОЕ РОССИЯ",
                    "producer": "Сан ИнБев напитки",
                    "format": "Гипермаркет Хабаровск",
                    "city": "Хабаровск"
                },
                {
                    "store": "Самбери 22",
                    "item": "Напиток пив б/алк ЭССА ананас/грейпфр 0,45л ж/б",
                    "itemCode": 471946,
                    "order": "0200998b-b63d-11ec-813c-005056911f21",
                    "orderNumber": "F2200016570",
                    "orderDate": "2022-04-05T15:00:00",
                    "supplier": "Компания Арсенал ООО (быв Арсенал ООО)",
                    "supplierCode": 11483,
                    "quantityOrdered": 48,
                    "sumOrdered": 2472.48,
                    "quantityUnderdelivery": 48,
                    "sumUnderdelivery": 2472.48,
                    "orderStatus": "НедопоставкаПодтвержденаМенеджером",
                    "receiptDate": "2022-04-06T00:00:00",
                    "numberTtn": "",
                    "documentDate": "",
                    "reason": "Поставщик не указал причину",
                    "supplierComment": "",
                    "managerComment": "",
                    "segment": "280 ПИВО, НАПИТКИ СЛАБОАЛКОГОЛЬНЫЕ",
                    "category": "ПИВО БЕЗАЛКОГОЛЬНОЕ",
                    "family": "ПИВО БЕЗАЛКОГОЛЬНОЕ РОССИЯ",
                    "producer": "Сан ИнБев напитки",
                    "format": "Гипермаркет Хабаровск",
                    "city": "Хабаровск"
                }
            ],
            "store": "Самбери 22",
            "itemCode": 471946,
            "order": "0200998b-b63d-11ec-813c-005056911f21",
            "supplierCode": 11483
        }
        """)

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_messages(self) -> List[KafkaMessageData]:

        self.app_logger.logger.debug('Загружаем данные из Кафки...')

        messages: List[KafkaMessageData] = []

        async for mess in self._next():
            if mess is None:
                msg_err = f"Не удалось получить порцию данных их Kafka"
                self.app_logger.logger.error(msg_err)
                raise GetMessagesKafkaException(msg_err)

            messages.append(self._model.parse_raw(mess.value))

        return messages
