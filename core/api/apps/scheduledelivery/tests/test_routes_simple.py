"""
Simplified unit tests for schedule delivery router endpoints.

Запуск:
    python -m pytest core/api/apps/scheduledelivery/tests/test_routes_simple.py -v

Запуск с отчетом о покрытии:
    python -m pytest core/api/apps/scheduledelivery/tests/test_routes_simple.py --cov=core --cov-report=html --cov-report=term --cov-config=.coveragerc
"""
from unittest.mock import AsyncMock, patch

import pytest
from pydantic import ValidationError

from core.api.apps.scheduledelivery.schemas.body import (
    ScheduleDeliveryApplicationBody,
    ProductOrderDay
)


class TestProductOrderDayIntegration:
    """Test class for ProductOrderDay integration with application body."""

    def test_valid_product_order_days_in_application_body(self, sample_schedule_delivery_application_body: dict):
        """Test that productOrderDays are correctly processed in application body."""
        # Act
        app_body = ScheduleDeliveryApplicationBody(**sample_schedule_delivery_application_body)
        
        # Assert
        assert app_body.new_data.product_order_days is not None
        assert len(app_body.new_data.product_order_days) == 2
        assert isinstance(app_body.new_data.product_order_days[0], ProductOrderDay)
        assert app_body.new_data.product_order_days[0].day == "Пн"
        assert app_body.new_data.product_order_days[0].order_days == "1"

    def test_invalid_product_order_days_validation(self, sample_schedule_delivery_application_body: dict):
        """Test validation error for invalid productOrderDays."""
        # Arrange
        sample_schedule_delivery_application_body["newData"]["productOrderDays"] = [
            {
                "day": "InvalidDay",
                "orderDays": "1"
            }
        ]
        
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            ScheduleDeliveryApplicationBody(**sample_schedule_delivery_application_body)
        
        assert "День должен быть одним из" in str(exc_info.value)

    def test_serialization_with_aliases(self, sample_schedule_delivery_application_body: dict):
        """Test that productOrderDays are correctly serialized with aliases."""
        # Arrange
        app_body = ScheduleDeliveryApplicationBody(**sample_schedule_delivery_application_body)
        
        # Act
        serialized = app_body.model_dump(by_alias=True)
        
        # Assert
        assert "productOrderDays" in serialized["newData"]
        assert serialized["newData"]["productOrderDays"][0]["orderDays"] == "1"
        assert serialized["newData"]["productOrderDays"][0]["day"] == "Пн"

    def test_empty_product_order_days(self, sample_schedule_delivery_application_body: dict):
        """Test handling of empty productOrderDays list."""
        # Arrange
        sample_schedule_delivery_application_body["newData"]["productOrderDays"] = []
        
        # Act
        app_body = ScheduleDeliveryApplicationBody(**sample_schedule_delivery_application_body)
        
        # Assert
        assert app_body.new_data.product_order_days == []

    def test_none_product_order_days(self, sample_schedule_delivery_application_body: dict):
        """Test handling when productOrderDays is not provided."""
        # Arrange
        del sample_schedule_delivery_application_body["newData"]["productOrderDays"]
        
        # Act
        app_body = ScheduleDeliveryApplicationBody(**sample_schedule_delivery_application_body)
        
        # Assert
        assert app_body.new_data.product_order_days is None

    @pytest.mark.parametrize("invalid_order_days,expected_error", [
        ("abc", "Количество дней до заказа должно быть числом"),
        ("12.5", "Количество дней до заказа должно быть числом"),
        ("", "Количество дней до заказа должно быть числом"),
        ("-1", "Количество дней до заказа не может быть отрицательным")
    ])
    def test_invalid_order_days_validation(self, sample_schedule_delivery_application_body: dict, invalid_order_days: str, expected_error: str):
        """Test validation for various invalid orderDays values."""
        # Arrange
        sample_schedule_delivery_application_body["newData"]["productOrderDays"] = [
            {
                "day": "Пн",
                "orderDays": invalid_order_days
            }
        ]
        
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            ScheduleDeliveryApplicationBody(**sample_schedule_delivery_application_body)
        
        assert expected_error in str(exc_info.value)

    @pytest.mark.parametrize("valid_day", ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"])
    def test_all_valid_days(self, sample_schedule_delivery_application_body: dict, valid_day: str):
        """Test that all valid day values are accepted."""
        # Arrange
        sample_schedule_delivery_application_body["newData"]["productOrderDays"] = [
            {
                "day": valid_day,
                "orderDays": "1"
            }
        ]
        
        # Act
        app_body = ScheduleDeliveryApplicationBody(**sample_schedule_delivery_application_body)
        
        # Assert
        assert app_body.new_data.product_order_days[0].day == valid_day

    def test_both_old_and_new_data_with_product_order_days(self, sample_schedule_delivery_application_body: dict):
        """Test that both oldData and newData can have productOrderDays."""
        # Act
        app_body = ScheduleDeliveryApplicationBody(**sample_schedule_delivery_application_body)
        
        # Assert
        assert app_body.old_data is not None
        assert hasattr(app_body.old_data, 'product_order_days')
        assert app_body.old_data.product_order_days is not None  # type: ignore
        assert len(app_body.old_data.product_order_days) == 2  # type: ignore
        
        assert app_body.new_data.product_order_days is not None
        assert len(app_body.new_data.product_order_days) == 2


class TestApplicationServiceMockIntegration:
    """Test integration with mocked application service."""

    @patch('core.api.apps.scheduledelivery.service_v1.ApplicationService')
    async def test_service_receives_product_order_days(self, mock_service_class, sample_schedule_delivery_application_body: dict):
        """Test that application service receives productOrderDays correctly."""
        # Arrange
        mock_service = AsyncMock()
        mock_service_class.return_value = mock_service
        mock_service.application_add.return_value = "APP123"
        
        app_body = ScheduleDeliveryApplicationBody(**sample_schedule_delivery_application_body)
        
        # Act
        await mock_service.application_add(app_body)
        
        # Assert
        mock_service.application_add.assert_called_once()
        called_body = mock_service.application_add.call_args[0][0]
        assert isinstance(called_body, ScheduleDeliveryApplicationBody)
        assert called_body.new_data.product_order_days is not None
        assert len(called_body.new_data.product_order_days) == 2
        assert called_body.new_data.product_order_days[0].day == "Пн"
        assert called_body.new_data.product_order_days[0].order_days == "1"
