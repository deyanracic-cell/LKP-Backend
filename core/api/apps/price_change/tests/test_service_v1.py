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
    async def test_get_applications_success(self, service: PriceChangeService):
        """Тест успешного получения заявок."""

        expected_data = [{"id": "123", "name": "Test Application"}]
        mock_response = {
            "data": expected_data,
            "error": False,
        }

        with patch.object(service, "_PriceChangeService__client1C") as mock_client:
            mock_client.get_endpoint = AsyncMock(return_value=mock_response)

            result = await service.get_applications(supplier_id="supplier_123", application_id="app_456")

            assert result == expected_data
            mock_client.get_endpoint.assert_called_once()
            call_args = mock_client.get_endpoint.call_args
            # Метод использует supplier_id в URL и application_id в query параметрах
            assert call_args[0][0] == "price/applications/supplier_123/"
            assert call_args[0][2] == {"priceChangeAppId": "app_456"}

    @pytest.mark.asyncio
    async def test_get_applications_with_error(self, service: PriceChangeService):
        """Тест получения заявок с ошибкой."""

        # используем тестовые данные с корректными messages
        mock_response = {
            "data": [],
            "error": True,
            "messages": ["Test error message"],
            "status_code": 404,
        }

        with patch.object(service, "_PriceChangeService__client1C") as mock_client:
            mock_client.get_endpoint = AsyncMock(return_value=mock_response)

            # ожидаем PriceChangeException из _validate, а не ApplicationGetException
            with pytest.raises(PriceChangeException):
                await service.get_applications(supplier_id="supplier_123")

    @pytest.mark.asyncio
    @patch("core.api.apps.price_change.service_v1.logger")
    async def test_application_send_to_approve_success(
        self, mock_logger: Mock, service: PriceChangeService, mock_send_body: Mock
    ):
        """Тест успешной отправки заявки на согласование."""

        mock_response = {
            "data": "success_result",
            "error": False,
        }

        with patch.object(service, "_PriceChangeService__client1C") as mock_client:
            mock_client.post_endpoint = AsyncMock(return_value=mock_response)

            # мокаем метод application_chg
            with patch.object(service, "application_chg", new_callable=AsyncMock) as mock_app_chg:
                mock_app_chg.return_value = IdData(id="updated_id")

                result = await service.application_send_to_approve(mock_send_body)

                assert result == ["success_result"]
                mock_app_chg.assert_called_once()
                mock_client.post_endpoint.assert_called_once()

                # Проверка логирования успеха
                mock_logger.info.assert_called()
                log_call = mock_logger.info.call_args[0][0]
                assert "успешно отправлена на согласование" in log_call
                assert "test_app_id_123" in log_call

    @pytest.mark.asyncio
    @patch("core.api.apps.price_change.service_v1.logger")
    async def test_application_send_to_approve_error(
        self, mock_logger: Mock, service: PriceChangeService, mock_send_body: Mock
    ):
        """Тест ошибки при отправке заявки на согласование."""

        # добавляем messages для корректной работы _validate
        mock_response = {
            "data": None,
            "error": True,
            "messages": ["Internal server error"],
            "status_code": 500,
        }

        with patch.object(service, "_PriceChangeService__client1C") as mock_client:
            mock_client.post_endpoint = AsyncMock(return_value=mock_response)

            # мокаем метод application_chg
            with patch.object(service, "application_chg", new_callable=AsyncMock) as mock_app_chg:
                mock_app_chg.return_value = IdData(id="updated_id")

                # ожидаем ExternalServiceException из-за обертки в application_send_to_approve
                with pytest.raises(ExternalServiceException) as exc_info:
                    await service.application_send_to_approve(mock_send_body)

                # Проверяем что ошибка содержит правильное сообщение
                assert "Ошибка отправки заявки на согласование" in str(exc_info.value)

                # Проверка логирования ошибки
                mock_logger.error.assert_called()
                error_calls = [call.args[0] for call in mock_logger.error.call_args_list]
                assert any("test_app_id_123" in call for call in error_calls)

    @pytest.mark.asyncio
    async def test_get_wares_groups_success(self, service: PriceChangeService):
        """Тест успешного получения групп товаров."""

        expected_data = [{"id": "group_1", "name": "Test Group"}]
        mock_response = {
            "data": expected_data,
            "error": False,
        }

        with patch.object(service, "_PriceChangeService__client1C") as mock_client:
            mock_client.get_endpoint = AsyncMock(return_value=mock_response)

            result = await service.get_wares_groups(supplier_id="supplier_123", show_disabled=True)

            assert result == expected_data
            mock_client.get_endpoint.assert_called_once()
            call_args = mock_client.get_endpoint.call_args
            assert call_args[0][0] == "price/priceGroups/supplier_123/"
            assert call_args[0][2]["showDisabled"] == 1

    @pytest.mark.asyncio
    @patch("core.api.apps.price_change.service_v1.logger")
    async def test_application_add_success(self, mock_logger: Mock, service: PriceChangeService, mock_body: Mock):
        """Тест успешного создания заявки."""

        expected_data = "new_application_id_123"
        mock_response = {
            "data": expected_data,
            "error": False,
        }

        with patch.object(service, "_PriceChangeService__client1C") as mock_client:
            mock_client.post_endpoint = AsyncMock(return_value=mock_response)

            result = await service.application_add(mock_body)

            assert result == expected_data
            mock_client.post_endpoint.assert_called_once()

            # Проверка логирования успеха
            mock_logger.info.assert_called()
            log_call = mock_logger.info.call_args[0][0]
            assert "успешно создана" in log_call
            assert expected_data in log_call

    @pytest.mark.asyncio
    @patch("core.api.apps.price_change.service_v1.logger")
    async def test_get_excel_error(self, mock_logger: Mock, service: PriceChangeService):
        """Тест ошибки при получении Excel файла."""

        with patch.object(service, "_PriceChangeService__client1C") as mock_client:
            mock_client.get_endpoint = AsyncMock(side_effect=Exception("1C service error"))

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

        params = {}

        result = service._add_parameter("test_param", "test_value", params)

        assert result["test_param"] == "test_value"

    def test_add_parameter_without_value(self, service: PriceChangeService):
        """Тест добавления параметра без значения."""

        params = {}

        result = service._add_parameter("test_param", None, params)

        assert "test_param" not in result

    def test_validate_empty_content(self, service: PriceChangeService):
        """Тест валидации пустого контента."""
        with pytest.raises(Exception) as exc_info:
            service._validate(None)

        assert "при получении данных произошла ошибка" in str(exc_info.value)

    def test_validate_content_with_error(self, service: PriceChangeService):
        """Тест валидации контента с ошибкой."""

        content = {"error": True, "messages": ["Test error message"]}

        with pytest.raises(PriceChangeException) as exc_info:
            service._validate(content)

        assert "Test error message" in str(exc_info.value)

    def test_validate_success_content(self, service: PriceChangeService):
        """Тест валидации успешного контента."""

        content = {"data": "test_data", "error": False}

        # не должно выбросить исключение
        service._validate(content)
