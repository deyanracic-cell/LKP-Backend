import dataclasses
from typing import Dict, List

from confluent_kafka.admin import AdminClient
from loguru import logger


@dataclasses.dataclass
class KafkaAdminConfiguration:
    """Конфигурация Kafka AdminClient."""

    bootstrap_servers: str
    user: str
    password: str


@dataclasses.dataclass
class KafkaTopicMetadata:
    """Контейнер метаданных топика Kafka."""

    name: str
    partitions: int
    replication_factor: int


@dataclasses.dataclass
class KafkaAdminService:
    """Сервис административных операций Kafka (метаданные, информация о топиках)."""

    _configuration: KafkaAdminConfiguration

    async def connect(self):
        """Создание подключения AdminClient."""
        self._admin = AdminClient(
            {
                "bootstrap.servers": self._configuration.bootstrap_servers,
                "security.protocol": "SASL_PLAINTEXT",
                "sasl.mechanism": "PLAIN",
                "sasl.username": self._configuration.user,
                "sasl.password": self._configuration.password,
            }
        )

    async def list_topics(self) -> List[KafkaTopicMetadata]:
        """Получение списка всех доступных топиков с метаданными."""
        try:
            metadata = self._admin.list_topics(timeout=5)
            topics = []

            for topic_name, topic_metadata in metadata.topics.items():
                # Пропускаем внутренние топики
                if topic_name.startswith("__"):
                    continue

                partitions = len(topic_metadata.partitions)
                replication = len(topic_metadata.partitions[0].replicas) if partitions > 0 else 0

                topics.append(
                    KafkaTopicMetadata(name=topic_name, partitions=partitions, replication_factor=replication)
                )

            return sorted(topics, key=lambda t: t.name)
        except Exception as e:
            logger.error(f"Ошибка получения списка топиков Kafka: {e}")
            raise

    async def get_topic_info(self, topic_name: str) -> Dict:
        """Получение детальной информации о конкретном топике."""
        try:
            metadata = self._admin.list_topics(topic=topic_name, timeout=5)
            topic_metadata = metadata.topics.get(topic_name)

            if not topic_metadata:
                return None

            partitions_info = []
            for partition_id, partition_metadata in topic_metadata.partitions.items():
                partitions_info.append(
                    {
                        "id": partition_id,
                        "leader": partition_metadata.leader,
                        "replicas": partition_metadata.replicas,
                        "isrs": partition_metadata.isrs,
                    }
                )

            return {
                "name": topic_name,
                "partitions": partitions_info,
                "partition_count": len(partitions_info),
            }
        except Exception as e:
            logger.error(f"Ошибка получения информации о топике {topic_name}: {e}")
            raise
