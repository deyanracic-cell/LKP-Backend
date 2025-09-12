"""Конфигурация тестов для price_change модуля."""

from unittest.mock import AsyncMock, Mock

import pytest


@pytest.fixture
def mock_client_1c() -> AsyncMock:
    """Mock 1C client."""
    client = AsyncMock()
    client.get = AsyncMock()
    client.post = AsyncMock()
    client.put = AsyncMock()
    client.delete = AsyncMock()
    client.patch = AsyncMock()
    return client


@pytest.fixture
def mock_client_1c_container(mock_client_1c: AsyncMock) -> Mock:
    """Mock 1C client container."""
    container = Mock()
    container.service.return_value = mock_client_1c
    return container


@pytest.fixture
def mock_logger() -> Mock:
    """Mock logger."""
    return Mock()
