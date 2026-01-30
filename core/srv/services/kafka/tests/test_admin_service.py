from unittest.mock import MagicMock

import pytest

from core.srv.services.kafka.admin_service import KafkaAdminConfiguration, KafkaAdminService


@pytest.fixture
def kafka_admin_config():
    return KafkaAdminConfiguration(bootstrap_servers="localhost:9092", user="test_user", password="test_password")


@pytest.fixture
def kafka_admin_service(kafka_admin_config):
    return KafkaAdminService(_configuration=kafka_admin_config)


@pytest.mark.asyncio
async def test_list_topics(kafka_admin_service):
    """Тест получения списка топиков с фильтрацией внутренних топиков."""
    mock_admin = MagicMock()
    mock_metadata = MagicMock()

    mock_topic1 = MagicMock()
    mock_topic1.partitions = {0: MagicMock(replicas=[1, 2])}

    mock_topic2 = MagicMock()
    mock_topic2.partitions = {0: MagicMock(replicas=[1]), 1: MagicMock(replicas=[1])}

    mock_internal_topic = MagicMock()
    mock_internal_topic.partitions = {0: MagicMock(replicas=[1])}

    mock_metadata.topics = {
        "test_topic_1": mock_topic1,
        "test_topic_2": mock_topic2,
        "__consumer_offsets": mock_internal_topic,
    }

    mock_admin.list_topics.return_value = mock_metadata
    kafka_admin_service._admin = mock_admin

    topics = await kafka_admin_service.list_topics()

    assert len(topics) == 2
    assert topics[0].name == "test_topic_1"
    assert topics[0].partitions == 1
    assert topics[0].replication_factor == 2

    assert topics[1].name == "test_topic_2"
    assert topics[1].partitions == 2
    assert topics[1].replication_factor == 1


@pytest.mark.asyncio
async def test_get_topic_info(kafka_admin_service):
    """Тест получения детальной информации о топике."""
    mock_admin = MagicMock()
    mock_metadata = MagicMock()

    mock_partition0 = MagicMock()
    mock_partition0.leader = 1
    mock_partition0.replicas = [1, 2]
    mock_partition0.isrs = [1, 2]

    mock_partition1 = MagicMock()
    mock_partition1.leader = 2
    mock_partition1.replicas = [2, 3]
    mock_partition1.isrs = [2, 3]

    mock_topic = MagicMock()
    mock_topic.partitions = {0: mock_partition0, 1: mock_partition1}

    mock_metadata.topics = {"test_topic": mock_topic}
    mock_admin.list_topics.return_value = mock_metadata
    kafka_admin_service._admin = mock_admin

    topic_info = await kafka_admin_service.get_topic_info("test_topic")

    assert topic_info["name"] == "test_topic"
    assert topic_info["partition_count"] == 2
    assert len(topic_info["partitions"]) == 2
    assert topic_info["partitions"][0]["id"] == 0
    assert topic_info["partitions"][0]["leader"] == 1
    assert topic_info["partitions"][1]["id"] == 1


@pytest.mark.asyncio
async def test_get_topic_info_not_found(kafka_admin_service):
    """Тест получения информации о несуществующем топике."""
    mock_admin = MagicMock()
    mock_metadata = MagicMock()
    mock_metadata.topics = {}

    mock_admin.list_topics.return_value = mock_metadata
    kafka_admin_service._admin = mock_admin

    topic_info = await kafka_admin_service.get_topic_info("nonexistent")

    assert topic_info is None
