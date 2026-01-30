from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import HTTPException

from core.admin_panel.kafka_viewer import check_admin_role


@pytest.mark.asyncio
async def test_check_admin_role_success():
    """Тест успешной проверки admin роли."""
    mock_request = MagicMock()
    mock_user = MagicMock()
    mock_user.roles = ["role_id_1"]

    mock_role = MagicMock()
    mock_role.name = "admin"

    with (
        patch("core.admin_panel.kafka_viewer.get_item_user", return_value=mock_user),
        patch("core.admin_panel.kafka_viewer.engine.find", new_callable=AsyncMock, return_value=[mock_role]),
    ):
        result = await check_admin_role(mock_request)
        assert result == mock_user


@pytest.mark.asyncio
async def test_check_admin_role_not_authenticated():
    """Тест проверки admin роли при неаутентифицированном пользователе."""
    mock_request = MagicMock()

    with patch("core.admin_panel.kafka_viewer.get_item_user", return_value=None):
        with pytest.raises(HTTPException) as exc_info:
            await check_admin_role(mock_request)
        assert exc_info.value.status_code == 401
        assert exc_info.value.detail == "Не авторизован"


@pytest.mark.asyncio
async def test_check_admin_role_forbidden():
    """Тест проверки admin роли при отсутствии admin прав."""
    mock_request = MagicMock()
    mock_user = MagicMock()
    mock_user.roles = ["role_id_1"]

    mock_role = MagicMock()
    mock_role.name = "supplier"

    with (
        patch("core.admin_panel.kafka_viewer.get_item_user", return_value=mock_user),
        patch("core.admin_panel.kafka_viewer.engine.find", new_callable=AsyncMock, return_value=[mock_role]),
    ):
        with pytest.raises(HTTPException) as exc_info:
            await check_admin_role(mock_request)
        assert exc_info.value.status_code == 403
        assert exc_info.value.detail == "Требуется роль администратора"


@pytest.mark.asyncio
async def test_kafka_topics_list_success():
    """Тест успешного получения списка Kafka топиков."""
    from core.admin_panel.kafka_viewer import kafka_topics_list

    mock_request = MagicMock()
    mock_user = MagicMock()

    mock_topics = [
        MagicMock(name="topic1", partitions=3, replication_factor=2),
        MagicMock(name="topic2", partitions=1, replication_factor=1),
    ]

    with (
        patch("core.admin_panel.kafka_viewer.check_admin_role", return_value=mock_user),
        patch("core.admin_panel.kafka_viewer.KafkaAdminService") as mock_admin_service_class,
        patch("core.admin_panel.kafka_viewer.templates.TemplateResponse") as mock_template,
    ):
        mock_service = AsyncMock()
        mock_service.connect = AsyncMock()
        mock_service.list_topics = AsyncMock(return_value=mock_topics)
        mock_admin_service_class.return_value = mock_service

        await kafka_topics_list(mock_request)

        mock_template.assert_called_once()
        call_args = mock_template.call_args[0]
        assert call_args[0] == "kafka_topics.html"
        assert call_args[1]["topics"] == mock_topics
        assert call_args[1]["user_auth"] == mock_user


@pytest.mark.asyncio
async def test_kafka_topics_list_connection_error():
    """Тест обработки ошибки подключения при получении списка топиков."""
    from core.admin_panel.kafka_viewer import kafka_topics_list

    mock_request = MagicMock()
    mock_user = MagicMock()

    with (
        patch("core.admin_panel.kafka_viewer.check_admin_role", return_value=mock_user),
        patch("core.admin_panel.kafka_viewer.KafkaAdminService") as mock_admin_service_class,
        patch("core.admin_panel.kafka_viewer.templates.TemplateResponse") as mock_template,
    ):
        mock_service = AsyncMock()
        mock_service.connect = AsyncMock(side_effect=Exception("Connection failed"))
        mock_admin_service_class.return_value = mock_service

        await kafka_topics_list(mock_request)

        mock_template.assert_called_once()
        call_args = mock_template.call_args[0]
        assert call_args[1]["topics"] == []
        assert call_args[1]["error"] == "Не удалось подключиться к Kafka"


@pytest.mark.asyncio
async def test_kafka_topic_details_success():
    """Тест успешного получения детальной информации о топике и сообщениях."""
    from core.admin_panel.kafka_viewer import kafka_topic_details

    mock_request = MagicMock()
    mock_user = MagicMock()
    mock_user.login = "testuser"

    mock_topic_info = {"name": "test_topic", "partition_count": 3}
    mock_messages = [
        {"partition": 0, "offset": 100, "value": {"key": "value1"}},
        {"partition": 1, "offset": 200, "value": {"key": "value2"}},
    ]

    with (
        patch("core.admin_panel.kafka_viewer.check_admin_role", return_value=mock_user),
        patch("core.admin_panel.kafka_viewer.KafkaAdminService") as mock_admin_service_class,
        patch("core.admin_panel.kafka_viewer.KafkaConsumerService") as mock_consumer_service_class,
        patch("core.admin_panel.kafka_viewer.templates.TemplateResponse") as mock_template,
    ):
        mock_admin_service = AsyncMock()
        mock_admin_service.connect = AsyncMock()
        mock_admin_service.get_topic_info = AsyncMock(return_value=mock_topic_info)
        mock_admin_service_class.return_value = mock_admin_service

        mock_consumer_service = AsyncMock()
        mock_consumer_service.connect = AsyncMock()
        mock_consumer_service.peek_messages = AsyncMock(return_value=mock_messages)
        mock_consumer_service_class.return_value = mock_consumer_service

        await kafka_topic_details(mock_request, "test_topic", limit=100)

        mock_template.assert_called_once()
        call_args = mock_template.call_args[0]
        assert call_args[0] == "kafka_topic_details.html"
        assert call_args[1]["topic_name"] == "test_topic"
        assert call_args[1]["messages"] == mock_messages


@pytest.mark.asyncio
async def test_kafka_topic_details_not_found():
    """Тест возврата 404 при запросе несуществующего топика."""
    from core.admin_panel.kafka_viewer import kafka_topic_details

    mock_request = MagicMock()
    mock_user = MagicMock()

    with (
        patch("core.admin_panel.kafka_viewer.check_admin_role", return_value=mock_user),
        patch("core.admin_panel.kafka_viewer.KafkaAdminService") as mock_admin_service_class,
    ):
        mock_admin_service = AsyncMock()
        mock_admin_service.connect = AsyncMock()
        mock_admin_service.get_topic_info = AsyncMock(return_value=None)
        mock_admin_service_class.return_value = mock_admin_service

        with pytest.raises(HTTPException) as exc_info:
            await kafka_topic_details(mock_request, "nonexistent_topic")
        assert exc_info.value.status_code == 404
