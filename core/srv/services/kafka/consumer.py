import abc
import asyncio
import dataclasses
import json
import time
from typing import List

from confluent_kafka import Consumer
from loguru import logger
from pydantic import ValidationError

from core.srv.services.core.services import BaseService
from core.srv.services.kafka.schemas.messages import KafkaMessageData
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
    topic: str
    group_id: str = None
    run_duration_seconds: int = None


@dataclasses.dataclass
class KafkaConsumerService(BaseService, AbstractKafkaConsumer):
    # _id: str
    # _token: str
    _configuration: ConsumerConfiguration
    _model: KafkaMessageData

    async def connect(self):
        # Запрос на создание консюмера

        self._consumer = Consumer(
            {
                "bootstrap.servers": self._configuration.bootstrap_servers,
                "group.id": self._configuration.group_id,
                "security.protocol": "SASL_PLAINTEXT",
                "sasl.mechanism": "PLAIN",
                "sasl.username": self._configuration.user,
                "sasl.password": self._configuration.password,
                # 'enable.auto.commit': False,
                "auto.offset.reset": "earliest",
            }
        )

        # check connection
        self._consumer.list_topics(topic=self._configuration.topic, timeout=2)

        self._consumer.subscribe([self._configuration.topic])

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_messages(self) -> List[KafkaMessageData]:

        end_time = None
        if self._configuration.run_duration_seconds is not None:
            end_time = time.time() + self._configuration.run_duration_seconds

        while end_time is None or end_time > time.time():
            msg = self._consumer.poll(timeout=0.1)
            # self._consumer.commit()

            if msg is not None:
                try:
                    data = json.loads(msg.value())
                except json.JSONDecodeError:
                    self.app_logger.logger.error(f"Unable to decode message: {msg.value()}")
                    continue

                message = None

                try:
                    if isinstance(data, list):
                        for item in data:
                            yield self._model(**item)
                    else:
                        message = self._model(**data)
                except ValidationError:
                    self.app_logger.logger.error(f"Unable to validate message: {data}")
                    continue

                if message:
                    yield message
            else:
                await asyncio.sleep(1)
