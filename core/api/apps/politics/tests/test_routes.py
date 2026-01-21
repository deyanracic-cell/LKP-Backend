"""
Unit-тесты для API роутов Politics

Запуск тестов:
python -m pytest core/api/apps/politics/tests/test_routes.py --cov=core.api.apps.politics.routes \
--cov-report=html --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

from typing import List
from unittest.mock import AsyncMock, Mock, patch

import pytest

from core.api.apps.politics.exceptions import PoliticsException
from core.api.apps.politics.routes import api_get_politics
from core.api.apps.politics.schemas.data import PoliticsData
from core.api.apps.politics.schemas.responses import PoliticsResponseData
from core.base.schemas.responses import ErrorResponseData


class TestPoliticsRoutes:
    """
    Тесты для роутов Politics API

    Запуск тестов этого класса:
    python -m pytest core/api/apps/politics/tests/test_routes.py::TestPoliticsRoutes \
    --cov=core.api.apps.politics.routes --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.fixture
    def mock_service(self):
        """Создает mock PoliticsService для тестов"""
        return Mock()

    async def test_api_get_politics_success_with_data(
        self,
        mock_service,
        mock_politics_data_list: List[PoliticsData],
    ):
        """Тест успешного получения списка политик через API"""
        # Arrange
        mock_service.get_politics = AsyncMock(return_value=mock_politics_data_list)

        # Act
        result = await api_get_politics(service=mock_service)

        # Assert
        mock_service.get_politics.assert_called_once()
        assert isinstance(result, PoliticsResponseData)
        assert result.result_code == 0  # SuccessResponseData имеет result_code=0 по умолчанию
        assert len(result.data) == 2
        assert all(isinstance(item, PoliticsData) for item in result.data)

    async def test_api_get_politics_success_empty_list(self, mock_service):
        """Тест успешного получения пустого списка политик"""
        # Arrange
        mock_service.get_politics = AsyncMock(return_value=[])

        # Act
        result = await api_get_politics(service=mock_service)

        # Assert
        mock_service.get_politics.assert_called_once()
        assert isinstance(result, PoliticsResponseData)
        assert result.result_code == 0
        assert len(result.data) == 0

    async def test_api_get_politics_politics_exception(self, mock_service):
        """Тест обработки PoliticsException"""
        # Arrange
        error_message = "Ошибка при получении политик из БД"
        mock_service.get_politics = AsyncMock(side_effect=PoliticsException(error_message))

        # Act
        result = await api_get_politics(service=mock_service)

        # Assert
        mock_service.get_politics.assert_called_once()
        assert isinstance(result, ErrorResponseData)
        assert result.result_code == 1
        assert error_message in result.messages

    async def test_api_get_politics_unexpected_exception(self, mock_service):
        """Тест обработки неожиданного исключения"""
        # Arrange
        error_message = "Unexpected database error"
        mock_service.get_politics = AsyncMock(side_effect=Exception(error_message))

        # Act
        result = await api_get_politics(service=mock_service)

        # Assert
        mock_service.get_politics.assert_called_once()
        assert isinstance(result, ErrorResponseData)
        assert result.result_code == 1
        assert error_message in result.messages

    async def test_api_get_politics_service_returns_valid_data(
        self,
        mock_service,
        mock_politics_data: PoliticsData,
    ):
        """Тест валидации данных, возвращаемых сервисом"""
        # Arrange
        mock_service.get_politics = AsyncMock(return_value=[mock_politics_data])

        # Act
        result = await api_get_politics(service=mock_service)

        # Assert
        assert isinstance(result, PoliticsResponseData)
        assert len(result.data) == 1
        politics_item = result.data[0]
        assert politics_item.title == "Тестовая политика"
        assert politics_item.innerHTML == "<p>Контент политики</p>"
        assert len(politics_item.attachments) == 1

    @patch("core.api.apps.politics.routes.logger")
    async def test_api_get_politics_logs_politics_exception(self, mock_logger, mock_service):
        """Тест логирования PoliticsException"""
        # Arrange
        error_message = "Test exception"
        mock_service.get_politics = AsyncMock(side_effect=PoliticsException(error_message))

        # Act
        result = await api_get_politics(service=mock_service)

        # Assert
        assert isinstance(result, ErrorResponseData)
        mock_logger.error.assert_called_once()
        # Проверяем, что в логе упоминается PoliticsException
        call_args = mock_logger.error.call_args[0][0]
        assert "PoliticsException" in call_args or "Ошибка" in call_args

    @patch("core.api.apps.politics.routes.logger")
    async def test_api_get_politics_logs_unexpected_exception(self, mock_logger, mock_service):
        """Тест логирования неожиданного исключения"""
        # Arrange
        mock_service.get_politics = AsyncMock(side_effect=RuntimeError("Unexpected error"))

        # Act
        result = await api_get_politics(service=mock_service)

        # Assert
        assert isinstance(result, ErrorResponseData)
        mock_logger.error.assert_called_once()
        # Проверяем, что в логе упоминается неожиданная ошибка
        call_args = mock_logger.error.call_args[0][0]
        assert "Неожиданная ошибка" in call_args or "api_get_politics" in call_args

    async def test_api_get_politics_multiple_calls(
        self,
        mock_service,
        mock_politics_data_list: List[PoliticsData],
    ):
        """Тест множественных вызовов API"""
        # Arrange
        mock_service.get_politics = AsyncMock(return_value=mock_politics_data_list)

        # Act
        result1 = await api_get_politics(service=mock_service)
        result2 = await api_get_politics(service=mock_service)

        # Assert
        assert mock_service.get_politics.call_count == 2
        assert isinstance(result1, PoliticsResponseData)
        assert isinstance(result2, PoliticsResponseData)
        assert len(result1.data) == len(result2.data) == 2
        assert result1.result_code == 0
        assert result2.result_code == 0

    async def test_api_get_politics_with_large_dataset(self, mock_service):
        """Тест обработки большого набора данных"""
        # Arrange
        large_dataset = [
            PoliticsData(
                title=f"Политика {i}",
                innerHTML=f"<p>Контент {i}</p>",
                attachments=[],
            )
            for i in range(100)
        ]
        mock_service.get_politics = AsyncMock(return_value=large_dataset)

        # Act
        result = await api_get_politics(service=mock_service)

        # Assert
        assert isinstance(result, PoliticsResponseData)
        assert len(result.data) == 100
        assert result.result_code == 0

    async def test_api_get_politics_response_structure(
        self,
        mock_service,
        mock_politics_data: PoliticsData,
    ):
        """Тест структуры ответа API"""
        # Arrange
        mock_service.get_politics = AsyncMock(return_value=[mock_politics_data])

        # Act
        result = await api_get_politics(service=mock_service)

        # Assert
        assert isinstance(result, PoliticsResponseData)
        assert hasattr(result, "result_code")
        assert hasattr(result, "data")
        assert hasattr(result, "messages")
        assert result.result_code == 0
        assert isinstance(result.data, list)


class TestPoliticsRoutesIntegration:
    """
    Интеграционные тесты для роутов Politics

    Запуск тестов этого класса:
    python -m pytest core/api/apps/politics/tests/test_routes.py::TestPoliticsRoutesIntegration \
    --cov=core.api.apps.politics.routes --cov-report=html --cov-report=term \
    --cov-config=.coveragerc --junit-xml=junit.xml
    """

    @pytest.fixture
    def mock_service(self):
        """Создает mock PoliticsService для тестов"""
        return Mock()

    async def test_error_response_format(self, mock_service):
        """Тест формата ответа при ошибке"""
        # Arrange
        mock_service.get_politics = AsyncMock(side_effect=PoliticsException("Test error"))

        # Act
        result = await api_get_politics(service=mock_service)

        # Assert
        assert isinstance(result, ErrorResponseData)
        assert result.result_code == 1
        assert isinstance(result.messages, tuple) or isinstance(result.messages, list)
        assert len(result.messages) > 0

    async def test_success_response_format(
        self,
        mock_service,
        mock_politics_data: PoliticsData,
    ):
        """Тест формата успешного ответа"""
        # Arrange
        mock_service.get_politics = AsyncMock(return_value=[mock_politics_data])

        # Act
        result = await api_get_politics(service=mock_service)

        # Assert
        assert isinstance(result, PoliticsResponseData)
        assert result.result_code == 0
        assert isinstance(result.data, list)
        assert len(result.data) == 1
        # Проверяем, что каждый элемент data - это PoliticsData
        for item in result.data:
            assert isinstance(item, PoliticsData)
            assert hasattr(item, "title")
            assert hasattr(item, "innerHTML")
            assert hasattr(item, "attachments")
