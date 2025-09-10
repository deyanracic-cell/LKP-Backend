"""Фикстуры для тестов jobs модулей.

Запуск всех тестов модуля:
python -m pytest core/srv/jobs/tests/ --cov=core/srv/jobs --cov-report=html --cov-report=term --cov-config=.coveragerc -v
"""

import pytest
from unittest.mock import AsyncMock, MagicMock


@pytest.fixture
def mock_app_logger():
    """Мок логгера приложения."""
    return MagicMock()


@pytest.fixture
def mock_mongodb_engine():
    """Мок MongoDB engine."""
    return AsyncMock()


@pytest.fixture
def mock_kafka_service():
    """Мок Kafka сервиса."""
    return AsyncMock()


@pytest.fixture
def mock_notifications_service():
    """Мок сервиса уведомлений."""
    return AsyncMock()


@pytest.fixture
def mock_email_account():
    """Мок email аккаунта для exchangelib."""
    account = MagicMock()
    account.inbox.filter.return_value.order_by.return_value = []
    return account


@pytest.fixture
def mock_email_credentials():
    """Мок credentials для email."""
    return MagicMock()


@pytest.fixture
def sample_email_item():
    """Фикстура примера email элемента."""
    item = MagicMock()
    item.subject = "Test Email"
    item.sender = "test@example.com"
    item.datetime_received = "2024-01-01T10:00:00Z"
    item.attachments = []
    item.is_read = False
    return item


@pytest.fixture
def sample_xml_attachment():
    """Фикстура примера XML вложения."""
    attachment = MagicMock()
    attachment.content_type = "text/xml"
    attachment.name = "test.xml"
    attachment.content = b'<?xml version="1.0"?><catalog><delegatePublic heading="test" publicIdStartString="test123"/></catalog>'
    return attachment


@pytest.fixture
def sample_kafka_message():
    """Фикстура примера Kafka сообщения."""
    return {
        "id": "test_id",
        "status": "processed",
        "timestamp": "2024-01-01T10:00:00Z",
        "data": {"key": "value"}
    }
