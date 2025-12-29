"""Общие фикстуры для тестов модуля comm."""

from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, MagicMock

import pytest

if TYPE_CHECKING:
    from _pytest.fixtures import FixtureRequest
    from pytest_mock.plugin import MockerFixture

from core.api.apps.auth.models import User
from core.api.apps.comm.service_v1 import CommService
from core.srv.db.repositories.users import UserMongoRepository


@pytest.fixture
def mock_user() -> User:
    """Создать мок пользователя для тестирования.

    Returns:
        User: Тестовый пользователь с данными поставщика и сервисов
    """
    user = User(
        login="test_user@example.com",
        email="test_user@example.com",
        UUID="test-uuid-123",
        suppliers=[
            {"id": "supplier1", "name": "Test Supplier 1"},
            {"id": "supplier2", "name": "Test Supplier 2"},
        ],
        current_supplier={"id": "supplier1", "name": "Test Supplier 1"},
        services=["service1", "service2"],
        hashed_password="hashed_password",
    )
    return user


@pytest.fixture
def mock_client1c_protocol(mocker: "MockerFixture") -> AsyncMock:
    """Создать мок для Client1cProtocol.

    Args:
        mocker: фикстура pytest-mock

    Returns:
        AsyncMock: Мок-объект для Client1cProtocol
    """
    mock_client = mocker.AsyncMock()

    # Ответы по умолчанию для общих методов
    mock_client.get_user_segments.return_value = {"error": 0, "data": ["segment1", "segment2"]}
    mock_client.get_user_suppliers.return_value = {
        "error": 0,
        "data": {"suppliers": ["supplier1"], "currentSupplier": "supplier1"},
    }
    mock_client.get_stores.return_value = {
        "error": 0,
        "data": [{"id": "store1", "name": "Store 1"}],
    }
    mock_client.get_segments.return_value = {
        "error": 0,
        "data": [{"id": "seg1", "name": "Segment 1"}],
    }
    mock_client.get_wares_groups.return_value = {
        "error": 0,
        "data": [{"id": "wg1", "name": "Wares Group 1"}],
    }
    mock_client.get_available_stores.return_value = {
        "error": 0,
        "data": [{"id": "as1", "name": "Available Store 1"}],
    }
    mock_client.get_available_segments.return_value = {
        "error": 0,
        "data": [{"id": "aseg1", "name": "Available Segment 1"}],
    }
    mock_client.get_available_producers.return_value = {
        "error": 0,
        "data": [{"id": "prod1", "name": "Producer 1"}],
    }
    mock_client.get_endpoint.return_value = {
        "error": 0,
        "data": [{"id": "temp1", "name": "Temp Mode 1"}],
    }
    mock_client.get_supplier_wares_groups.return_value = {
        "error": 0,
        "data": [{"id": "swg1", "name": "Supplier Wares Group 1"}],
    }

    return mock_client


@pytest.fixture
def mock_user_repository(mocker: "MockerFixture") -> AsyncMock:
    """Создать мок для UserMongoRepository.

    Args:
        mocker: фикстура pytest-mock

    Returns:
        AsyncMock: Мок-объект для UserMongoRepository
    """
    mock_repo = mocker.AsyncMock(spec=UserMongoRepository)
    return mock_repo


@pytest.fixture
def comm_service(mock_client1c_protocol: AsyncMock, mock_user_repository: AsyncMock) -> CommService:
    """Создать CommService с мок-зависимостями.

    Args:
        mock_client1c_protocol: Мок Client1cProtocol
        mock_user_repository: Мок UserMongoRepository

    Returns:
        CommService: Экземпляр сервиса с мок-зависимостями
    """
    return CommService(_client1c=mock_client1c_protocol, _user_repository=mock_user_repository)
