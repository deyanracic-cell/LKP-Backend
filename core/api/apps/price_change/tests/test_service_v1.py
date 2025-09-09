"""Тесты для PriceChangeService.

Запуск тестов:
python -m pytest core/api/apps/price_change/tests/test_service_v1.py -v
"""

from unittest.mock import AsyncMock, Mock, patch

import pytest

from core.api.apps.price_change.exceptions import ExternalServiceException, PriceChangeException
from core.api.apps.price_change.schemas.data import IdData
from core.api.apps.price_change.service_v1 import PriceChangeService


class TestPriceChangeService:
    """Тесты для PriceChangeService."""

    @pytest.fixture
    def service(self, mock_client_1c_container: Mock) -> PriceChangeService:
        """Создание экземпляра PriceChangeService с мокированными зависимостями."""
        return PriceChangeService(mock_client_1c_container)

    @pytest.fixture
    def mock_body(self) -> Mock:
        """Mock для body в методах."""
        body = Mock()
        body.dict.return_value = {"test_key": "test_value"}
        return body

    @pytest.fixture
    def mock_send_body(self) -> Mock:
        """Mock для body в application_send_to_approve."""
        data_item = Mock()
        data_item.price_change_app_id = "test_app_id_123"
        data_item.dict.return_value = {"price_change_app_id": "test_app_id_123"}

        body = Mock()
        body.data = [data_item]
        body.user_uuid = "test_user_uuid"
        return body

    @pytest.mark.asyncio
    async def test_get_applications_success(self, service: PriceChangeService, mock_client_1c: AsyncMock):
        """Тест успешного получения заявок."""
        # Arrange
        expected_data = [{"id": "123", "name": "Test Application"}]
        mock_client_1c.get.return_value = {
            "data": expected_data,
            "error": False,
        }

        # Act
        result = await service.get_applications(supplier_id="supplier_123", application_id="app_456")

        # Assert
        assert result == expected_data
        mock_client_1c.get.assert_called_once()
        call_args = mock_client_1c.get.call_args
        assert "price/applications/supplier_123/" in call_args.kwargs["url"]
        assert call_args.kwargs["params"]["priceChangeAppId"] == "app_456"

    @pytest.mark.asyncio
    async def test_get_applications_with_error(self, service: PriceChangeService, mock_client_1c: AsyncMock):
        """Тест получения заявок с ошибкой."""

        # Arrange - используем тестовые данные с корректными messages
        mock_client_1c.get.return_value = {
            "data": [],
            "error": True,
            "messages": ["Test error message"],
            "status_code": 404,
        }

        # Act & Assert - ожидаем PriceChangeException из _validate, а не ApplicationGetException
        with pytest.raises(PriceChangeException):
            await service.get_applications(supplier_id="supplier_123")

    @pytest.mark.asyncio
    @patch("core.api.apps.price_change.service_v1.logger")
    async def test_application_send_to_approve_success(
        self, mock_logger: Mock, service: PriceChangeService, mock_client_1c: AsyncMock, mock_send_body: Mock
    ):
        """Тест успешной отправки заявки на согласование."""
        # Arrange
        mock_client_1c.post.return_value = {
            "data": "success_result",
            "error": False,
        }

        # Mock application_chg method
        with patch.object(service, "application_chg", new_callable=AsyncMock) as mock_app_chg:
            mock_app_chg.return_value = IdData(id="updated_id")

            # Act
            result = await service.application_send_to_approve(mock_send_body)

            # Assert
            assert result == ["success_result"]
            mock_app_chg.assert_called_once()
            mock_client_1c.post.assert_called_once()

            # Проверка логирования успеха
            mock_logger.info.assert_called()
            log_call = mock_logger.info.call_args[0][0]
            assert "успешно отправлена на согласование" in log_call
            assert "test_app_id_123" in log_call

    @pytest.mark.asyncio
    @patch("core.api.apps.price_change.service_v1.logger")
    async def test_application_send_to_approve_error(
        self, mock_logger: Mock, service: PriceChangeService, mock_client_1c: AsyncMock, mock_send_body: Mock
    ):
        """Тест ошибки при отправке заявки на согласование."""

        # Arrange - добавляем messages для корректной работы _validate
        mock_client_1c.post.return_value = {
            "data": None,
            "error": True,
            "messages": ["Internal server error"],
            "status_code": 500,
        }

        # Mock application_chg method
        with patch.object(service, "application_chg", new_callable=AsyncMock) as mock_app_chg:
            mock_app_chg.return_value = IdData(id="updated_id")

            # Act & Assert - ожидаем ExternalServiceException из-за обертки в application_send_to_approve
            with pytest.raises(ExternalServiceException) as exc_info:
                await service.application_send_to_approve(mock_send_body)

            # Проверяем что ошибка содержит правильное сообщение
            assert "Ошибка отправки заявки на согласование" in str(exc_info.value)

            # Проверка логирования ошибки
            mock_logger.error.assert_called()
            error_calls = [call.args[0] for call in mock_logger.error.call_args_list]
            assert any("test_app_id_123" in call for call in error_calls)

    @pytest.mark.asyncio
    async def test_get_wares_groups_success(self, service: PriceChangeService, mock_client_1c: AsyncMock):
        """Тест успешного получения групп товаров."""
        # Arrange
        expected_data = [{"id": "group_1", "name": "Test Group"}]
        mock_client_1c.get.return_value = {
            "data": expected_data,
            "error": False,
        }

        # Act
        result = await service.get_wares_groups(supplier_id="supplier_123", show_disabled=True)

        # Assert
        assert result == expected_data
        mock_client_1c.get.assert_called_once()
        call_args = mock_client_1c.get.call_args
        assert "price/priceGroups/supplier_123/" in call_args.args[0]
        assert call_args.kwargs["params"]["showDisabled"] == 1

    @pytest.mark.asyncio
    @patch("core.api.apps.price_change.service_v1.logger")
    async def test_application_add_success(
        self, mock_logger: Mock, service: PriceChangeService, mock_client_1c: AsyncMock, mock_body: Mock
    ):
        """Тест успешного создания заявки."""
        # Arrange
        expected_data = "new_application_id_123"
        mock_client_1c.post.return_value = {
            "data": expected_data,
            "error": False,
        }

        # Act
        result = await service.application_add(mock_body)

        # Assert
        assert result == expected_data
        mock_client_1c.post.assert_called_once()

        # Проверка логирования успеха
        mock_logger.info.assert_called()
        log_call = mock_logger.info.call_args[0][0]
        assert "успешно создана" in log_call
        assert expected_data in log_call

    @pytest.mark.asyncio
    @patch("core.api.apps.price_change.service_v1.logger")
    async def test_get_excel_error(self, mock_logger: Mock, service: PriceChangeService, mock_client_1c: AsyncMock):
        """Тест ошибки при получении Excel файла."""
        # Arrange
        mock_client_1c.get.side_effect = Exception("1C service error")

        # Act & Assert
        with pytest.raises(ExternalServiceException) as exc_info:
            await service.get_excel(supplier_id="supplier_123", wares_group="group_456")

        assert "Ошибка получения Excel" in str(exc_info.value)

        # Проверка логирования ошибки
        mock_logger.error.assert_called()
        log_call = mock_logger.error.call_args[0][0]
        assert "Ошибка при получении Excel файла" in log_call
        assert "supplier_id=supplier_123" in log_call
        assert "wares_group=group_456" in log_call

    def test_add_parameter_with_value(self, service: PriceChangeService):
        """Тест добавления параметра с значением."""
        # Arrange
        params = {}

        # Act
        result = service._add_parameter("test_param", "test_value", params)

        # Assert
        assert result["test_param"] == "test_value"

    def test_add_parameter_without_value(self, service: PriceChangeService):
        """Тест добавления параметра без значения."""
        # Arrange
        params = {}

        # Act
        result = service._add_parameter("test_param", None, params)

        # Assert
        assert "test_param" not in result

    def test_validate_empty_content(self, service: PriceChangeService):
        """Тест валидации пустого контента."""
        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            service._validate(None)

        assert "при получении данных произошла ошибка" in str(exc_info.value)

    def test_validate_content_with_error(self, service: PriceChangeService):
        """Тест валидации контента с ошибкой."""
        # Arrange
        content = {"error": True, "messages": ["Test error message"]}

        # Act & Assert
        with pytest.raises(PriceChangeException) as exc_info:
            service._validate(content)

        assert "Test error message" in str(exc_info.value)

    def test_validate_success_content(self, service: PriceChangeService):
        """Тест валидации успешного контента."""
        # Arrange
        content = {"data": "test_data", "error": False}

        # Act (не должно выбросить исключение)
        service._validate(content)
