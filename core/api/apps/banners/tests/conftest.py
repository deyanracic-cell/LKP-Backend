"""Общие фикстуры для тестов модуля banners."""

from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, MagicMock

import pytest

if TYPE_CHECKING:
    from _pytest.fixtures import FixtureRequest
    from pytest_mock.plugin import MockerFixture

from odmantic import ObjectId

from core.api.apps.auth.models import User
from core.api.apps.banners.models import Banner
from core.api.apps.banners.service_v1 import BannersService, ReportService


@pytest.fixture
def mock_user() -> User:
    """Создать мок пользователя для тестирования.

    Returns:
        User: Тестовый пользователь с ролями
    """
    role_id1 = ObjectId("507f1f77bcf86cd799439021")
    role_id2 = ObjectId("507f1f77bcf86cd799439022")

    user = User(
        login="test_user@example.com",
        email="test_user@example.com",
        UUID="test-uuid-123",
        roles=[role_id1, role_id2],
        suppliers=[{"id": "supplier1", "name": "Test Supplier 1"}],
        current_supplier={"id": "supplier1", "name": "Test Supplier 1"},
        services=["service1"],
        hashed_password="hashed_password",
    )
    return user


@pytest.fixture
def mock_banner() -> Banner:
    """Создать мок баннера для тестирования.

    Returns:
        Banner: Тестовый объект баннера
    """
    role_id = ObjectId("507f1f77bcf86cd799439021")

    banner = Banner(
        id="507f1f77bcf86cd799439011",
        name="test_banner",
        title="Test Banner",
        background="#FFFFFF",
        innerHTML="<p>Test Description</p>",
        enabled=True,
        priority=1,
        roles=[role_id],
    )
    return banner


@pytest.fixture
def mock_client1c_protocol(mocker: "MockerFixture") -> AsyncMock:
    """Создать мок для Client1cProtocol.

    Args:
        mocker: фикстура pytest-mock

    Returns:
        AsyncMock: Мок-объект для Client1cProtocol
    """
    mock_client = mocker.AsyncMock()

    # Ответ по умолчанию для отчета о товарообороте
    mock_client.get_endpoint.return_value = {
        "error": 0,
        "data": {
            "total_turnover": 1000000,
            "period": {"start": "2024-01-01", "end": "2024-01-31"},
            "items": [{"product": "Product 1", "quantity": 100, "amount": 50000}],
        },
    }

    return mock_client


@pytest.fixture
async def mock_engine(mocker: "MockerFixture") -> MagicMock:
    """Создать мок для MongoDB engine.

    Args:
        mocker: фикстура pytest-mock

    Returns:
        MagicMock: Мок-объект для engine
    """
    mock = mocker.MagicMock()
    mock.find = mocker.AsyncMock()
    mock.find_one = mocker.AsyncMock()
    mock.save = mocker.AsyncMock()
    return mock


@pytest.fixture
def banners_service() -> BannersService:
    """Создать экземпляр BannersService.

    Returns:
        BannersService: Экземпляр сервиса
    """
    return BannersService()


@pytest.fixture
def report_service(mock_client1c_protocol: AsyncMock) -> ReportService:
    """Создать ReportService с мок-зависимостями.

    Args:
        mock_client1c_protocol: Мок Client1cProtocol

    Returns:
        ReportService: Экземпляр сервиса с мок-зависимостями
    """
    return ReportService(_client1c=mock_client1c_protocol)
