import abc
import asyncio
import dataclasses
import json
import time
from typing import List

from confluent_kafka import OFFSET_BEGINNING, Consumer, TopicPartition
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
        """Создаем консюмера и проверяем соединение с топиком."""
        self._consumer = Consumer(
            {
                "bootstrap.servers": self._configuration.bootstrap_servers,
                "group.id": self._configuration.group_id,
                "security.protocol": "SASL_PLAINTEXT",
                "sasl.mechanism": "PLAIN",
                "sasl.username": self._configuration.user,
                "sasl.password": self._configuration.password,
                # "enable.auto.commit": False,
                "auto.offset.reset": "earliest",
            }
        )
        # Проверяем соединение и получаем метаданные топика
        metadata = self._consumer.list_topics(topic=self._configuration.topic, timeout=2)
        topic_metadata = metadata.topics.get(self._configuration.topic)

        if topic_metadata is None:
            raise RuntimeError(f"Topic {self._configuration.topic} not found")

        # Назначаем все partition вручную и переходим в начало топика
        partitions = [
            TopicPartition(self._configuration.topic, partition_id, OFFSET_BEGINNING)
            for partition_id in topic_metadata.partitions.keys()
        ]
        self._consumer.assign(partitions)

    @logger.catch(reraise=True, onerror=services_pipeline_logger.service.onerror)
    async def get_messages(self) -> List[KafkaMessageData]:
        """Читаем сообщения из топика до истечения времени."""
        end_time = None
        if self._configuration.run_duration_seconds is not None:
            end_time = time.time() + self._configuration.run_duration_seconds

        while end_time is None or end_time > time.time():
            msg = self._consumer.poll(timeout=5)

            if msg is not None:
                try:
                    data = json.loads(msg.value())
                except json.JSONDecodeError:
                    self.app_logger.logger.error(f"Не удалось декодировать сообщение: {msg.value()}")
                    continue

                message = None

                try:
                    if isinstance(data, list):
                        for item in data:
                            yield self._model(**item)
                    else:
                        message = self._model(**data)
                except ValidationError:
                    self.app_logger.logger.error(f"Не удалось валидировать сообщение: {data}")
                    continue

                if message:
                    yield message
            else:
                await asyncio.sleep(1)

    async def peek_messages(self, limit: int = 100) -> List[dict]:
        """Читаем последние N сообщений из топика без валидации (для админ панели)."""
        messages = []

        # Получаем текущие high watermarks для всех partition
        metadata = self._consumer.list_topics(topic=self._configuration.topic, timeout=2)
        topic_metadata = metadata.topics.get(self._configuration.topic)

        if not topic_metadata:
            return messages

        partitions = list(topic_metadata.partitions.keys())

        for partition_id in partitions:
            tp = TopicPartition(self._configuration.topic, partition_id)
            low, high = self._consumer.get_watermark_offsets(tp, timeout=2)

            # Читаем от (high - limit) до high
            start_offset = max(low, high - limit)
            tp.offset = start_offset
            self._consumer.assign([tp])

            partition_messages = []
            while len(partition_messages) < limit and start_offset < high:
                msg = self._consumer.poll(timeout=1)
                if msg is None:
                    break
                if msg.error():
                    break

                try:
                    data = json.loads(msg.value())
                    partition_messages.append(
                        {
                            "partition": partition_id,
                            "offset": msg.offset(),
                            "key": msg.key().decode() if msg.key() else None,
                            "value": data,
                            "timestamp": msg.timestamp()[1] if msg.timestamp()[0] > 0 else None,
                        }
                    )
                except (json.JSONDecodeError, UnicodeDecodeError):
                    partition_messages.append(
                        {
                            "partition": partition_id,
                            "offset": msg.offset(),
                            "key": "decode_error",
                            "value": str(msg.value()),
                            "timestamp": None,
                        }
                    )

            messages.extend(partition_messages)

        # Сортируем по timestamp по убыванию (новые сообщения сверху)
        messages.sort(key=lambda m: m.get("timestamp") or 0, reverse=True)
        return messages[:limit]
