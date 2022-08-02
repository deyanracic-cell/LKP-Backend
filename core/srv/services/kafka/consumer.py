import abc
import dataclasses
from typing import List

from loguru import logger

from core.srv.services.core.services import BaseService
from core.srv.services.kafka.exceptions import GetMessagesKafkaException
from core.srv.services.kafka.schemas.messages import KafkaMessages, KafkaMessage, KafkaMessageData
from core.srv.services.loggers import services_pipeline_logger
from fastavro import reader, parse_schema


schema = {
    "type": "record",
    "namespace": "nevada.rn.operative",
    "name": "historyOrders",
    "fields": [
        {   "name": "store", "type": "string"},
        {   "name": "itemCode", "type": "string"},
        {   "name": "order", "type": "uuid"},
        {   "name": "supplierCode", "type": "string"},
        {
            "name": "rows",
            "type": {
                "type": "array",
                "items":{
                    "name": "Account",
                    "type": "record",
                    "fields":[
                        {   "name": "store", "type": "string"},
                        {   "name": "item", "type": "string"},
                        {   "name": "itemCode", "type": "string"},
                        {   "name": "order", "type": "uuid"},
                        {   "name": "supplierCode", "type": "string"},
                        {   "name": "supplier", "type": "string"},
                        {   "name": "quantityOrdered", "type": "decimal"},
                        {   "name": "sumOrdered", "type": "decimal"},
                        {   "name": "quantityUnderdelivery", "type": "decimal"},
                        {   "name": "sumUnderdelivery", "type": "decimal"},
                        {   "name": "orderStatus", "type": "string"},
                        {   "name": "receiptDate", "type": "string"},
                        {   "name": "numberTtn", "type": "string"},
                        {   "name": "documentDate", "type": "string"},
                        {   "name": "reason", "type": "string"},
                        {   "name": "supplierComment", "type": "string"},
                        {   "name": "managerComment", "type": "string"},
                        {   "name": "segment", "type": "string"},
                        {   "name": "category", "type": "string"},
                        {   "name": "family", "type": "string"},
                        {   "name": "producer", "type": "string"},
                        {   "name": "format", "type": "string"},
                        {   "name": "city", "type": "string"}
                    ]
                }
            }
        }
    ]
}

class AbstractKafkaConsumer(abc.ABC):
    @abc.abstractmethod
    async def get_messages(self):
        """
        Загрузка сообщений через консюмера Кафки
        """


@dataclasses.dataclass
class ConsumerConfiguration:
    bootstrap_servers: str
    user: str
    password: str


class KafkaConsumer(BaseService, AbstractKafkaConsumer):
    _id: str
    _token: str
    _configuration: ConsumerConfiguration
    _model = KafkaMessageData

    async def _create(self):
        # Запрос на создание консюмера
        self._id = ''
        self._token = ''
        self._model = KafkaMessageData

    async def _next(self) -> KafkaMessage:
        yield KafkaMessage(key='_key_1', is_partition_eof=False, value= """
        <record name="historyOrders" namespace="nevada.rn.operative">
            <string name="store">Дискаунтер 23</string>
            <string name="itemCode">497 254</string>
            <uuid name="order">14f01a93-5292-4036-8184-0aacbd56373e</uuid>
            <string name="supplierCode">8 592</string>
            <array name="rows">
               <record>
                   <string name="store">Дискаунтер 23</string>
                   <string name="item">Огурчики "По домашнему" без уксуса</string>
                   <string name="itemCode">497 254</string>
                   <uuid name="order">14f01a93-5292-4036-8184-0aacbd56373e</uuid>
                   <string name="orderDate">2021-12-01T06:36:09</string>
                   <string name="orderNumber">A2300004674</string>
                   <string name="supplierCode">8 592</string>
                   <string name="supplier">Дальневосточный Континент ООО(быв Континент ДВ)</string>
                   <decimal name="quantityOrdered">6</decimal>
                   <decimal name="sumOrdered">923.34</decimal>
                   <decimal name="quantityUnderdelivery">6</decimal>
                   <decimal name="sumUnderdelivery">923.34</decimal>
                   <string name="orderStatus">НедопоставкаНеОбработанаМенеджером</string>
                   <string name="receiptDate">2021-12-07T00:00:00</string>
                   <string name="numberTtn"/>
                   <string name="documentDate"/>
                   <string name="reason">Приехал по графику- не приняли</string>
                   <string name="supplierComment">Доставка на РЦ</string>
                   <string name="managerComment"/>
                   <string name="segment">245 КОНСЕРВАЦИЯ МЯСНАЯ, РЫБНАЯ, ОВОЩНАЯ, ПРОЧАЯ</string>
                   <string name="category">ОГУРЦЫ (КОНСЕРВАЦИЯ)</string>
                   <string name="family">ОГУРЦЫ ОТ 750МЛ (КОНСЕРВАЦИЯ)</string>
                   <string name="producer">Дальневосточный Континент</string>
                   <string name="format">Дискаунтер Комсомольск</string>
                   <string name="city">Комсомольск-на-Амуре</string>
                </record>
            </array>
        </record>
        """)

        yield KafkaMessage(key='_key_2_', is_partition_eof=True, value=None)

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_messages(self) -> KafkaMessages:

        self.app_logger.logger.debug('Загружаем данные из Кафки...')

        messages: List[KafkaMessageData] = []

        for mess in self._next():
            if mess is None:
                msg_err = f"Не удалось получить порцию данных их Kafka"

                self.app_logger.logger.error(msg_err)
                raise GetMessagesKafkaException(msg_err)
            self._model.parse_raw(mess)
            messages.append(mess.)

        return messages