"""
Unit tests for schedule delivery schemas.

Запуск:
    python -m pytest core/api/apps/scheduledelivery/tests/test_schemas.py -v

Запуск с отчетом о покрытии:
    python -m pytest core/api/apps/scheduledelivery/tests/test_schemas.py --cov=core --cov-report=html --cov-report=term --cov-config=.coveragerc
"""
import pytest
from pydantic import ValidationError

from core.api.apps.scheduledelivery.schemas.body import (
    ProductOrderDay,
    ScheduleDeliveryApplicationBody,
    ScheduleDeliveryApplicationData,
)

# TYPE_CHECKING block removed - not needed for this test file


class TestProductOrderDay:
    """Test class for ProductOrderDay schema."""

    def test_product_order_day_valid_data(self):
        """Test ProductOrderDay with valid data."""
        # Arrange & Act
        product_order_day = ProductOrderDay(day="Пн", orderDays="1")
        
        # Assert
        assert product_order_day.day == "Пн"
        assert product_order_day.order_days == "1"

    def test_product_order_day_all_valid_days(self):
        """Test ProductOrderDay with all valid days."""
        valid_days = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
        
        for day in valid_days:
            product_order_day = ProductOrderDay(day=day, orderDays="1")
            assert product_order_day.day == day

    def test_product_order_day_invalid_day(self):
        """Test ProductOrderDay with invalid day."""
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            ProductOrderDay(day="Понедельник", orderDays="1")
        
        assert "День должен быть одним из" in str(exc_info.value)

    def test_product_order_day_invalid_order_days_string(self):
        """Test ProductOrderDay with invalid order_days (non-numeric string)."""
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            ProductOrderDay(day="Пн", orderDays="invalid")
        
        assert "Количество дней до заказа должно быть числом" in str(exc_info.value)
    
    def test_product_order_day_negative_order_days(self):
        """Test ProductOrderDay with negative order_days."""
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            ProductOrderDay(day="Пн", orderDays="-1")
        
        assert "Количество дней до заказа не может быть отрицательным" in str(exc_info.value)

    def test_product_order_day_valid_numeric_order_days(self):
        """Test ProductOrderDay with various valid numeric order_days."""
        valid_order_days = ["0", "1", "7", "10", "365"]
        
        for order_days in valid_order_days:
            product_order_day = ProductOrderDay(day="Пн", orderDays=order_days)
            assert product_order_day.order_days == order_days

    def test_product_order_day_with_alias(self):
        """Test ProductOrderDay creation with field aliases."""
        # Arrange
        data = {
            "day": "Пн",
            "orderDays": "1"
        }
        
        # Act
        product_order_day = ProductOrderDay(**data)
        
        # Assert
        assert product_order_day.day == "Пн"
        assert product_order_day.order_days == "1"

    def test_product_order_day_model_dump(self):
        """Test ProductOrderDay model serialization."""
        # Arrange
        product_order_day = ProductOrderDay(day="Пн", orderDays="1")
        
        # Act
        dumped = product_order_day.model_dump(by_alias=True)
        
        # Assert
        expected = {
            "day": "Пн",
            "orderDays": "1"
        }
        assert dumped == expected


class TestScheduleDeliveryApplicationData:
    """Test class for ScheduleDeliveryApplicationData schema with productOrderDays."""

    @pytest.fixture
    def base_application_data(self) -> dict:
        """Base application data without productOrderDays."""
        return {
            "storeList": "1,2,3",
            "waresGroups": "10,20,30",
            "producers": "100,200,300",
            "tempMode": "1",
            "periodicity": 2,
            "weekendsOrder": "Сб,Вс",
            "timeOrder": "12:00",
            "sending": "email",
            "dateFrom": "2024-01-01",
            "dateTo": "2024-12-31",
            "comment": "Test comment",
            "deliveryDays": [
                {"day": "Пн", "orderDays": "1"}
            ]
        }

    def test_application_data_with_product_order_days(self, base_application_data: dict):
        """Test ScheduleDeliveryApplicationData with productOrderDays."""
        # Arrange
        base_application_data["productOrderDays"] = [
            {"day": "Пн", "orderDays": "1"},
            {"day": "Чт", "orderDays": "2"}
        ]
        
        # Act
        app_data = ScheduleDeliveryApplicationData(**base_application_data)
        
        # Assert
        assert app_data.product_order_days is not None
        assert len(app_data.product_order_days) == 2
        assert app_data.product_order_days[0].day == "Пн"
        assert app_data.product_order_days[0].order_days == "1"
        assert app_data.product_order_days[1].day == "Чт"
        assert app_data.product_order_days[1].order_days == "2"

    def test_application_data_without_product_order_days(self, base_application_data: dict):
        """Test ScheduleDeliveryApplicationData without productOrderDays."""
        # Act
        app_data = ScheduleDeliveryApplicationData(**base_application_data)
        
        # Assert
        assert app_data.product_order_days is None

    def test_application_data_with_empty_product_order_days(self, base_application_data: dict):
        """Test ScheduleDeliveryApplicationData with empty productOrderDays list."""
        # Arrange
        base_application_data["productOrderDays"] = []
        
        # Act
        app_data = ScheduleDeliveryApplicationData(**base_application_data)
        
        # Assert
        assert app_data.product_order_days == []

    def test_application_data_with_invalid_product_order_days(self, base_application_data: dict):
        """Test ScheduleDeliveryApplicationData with invalid productOrderDays."""
        # Arrange
        base_application_data["productOrderDays"] = [
            {"day": "InvalidDay", "orderDays": "1"}
        ]
        
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            ScheduleDeliveryApplicationData(**base_application_data)
        
        assert "День должен быть одним из" in str(exc_info.value)


class TestScheduleDeliveryApplicationBody:
    """Test class for ScheduleDeliveryApplicationBody schema."""

    @pytest.fixture 
    def application_data(self) -> dict:
        """Sample application data."""
        return {
            "storeList": "1,2,3",
            "waresGroups": "10,20,30", 
            "producers": "100,200,300",
            "tempMode": "1",
            "periodicity": 2,
            "weekendsOrder": "Сб,Вс",
            "timeOrder": "12:00",
            "sending": "email",
            "dateFrom": "2024-01-01",
            "dateTo": "2024-12-31",
            "comment": "Test comment",
            "deliveryDays": [
                {"day": "Пн", "orderDays": "1"}
            ],
            "productOrderDays": [
                {"day": "Пн", "orderDays": "1"},
                {"day": "Чт", "orderDays": "1"}
            ]
        }

    def test_application_body_with_product_order_days(self, application_data: dict):
        """Test ScheduleDeliveryApplicationBody with productOrderDays in both old and new data."""
        # Arrange
        body_data = {
            "oldData": application_data,
            "newData": application_data,
            "supplierCode": "SUP001",
            "sdApplicationId": "APP001",
            "userUuid": "user-uuid-123",
            "isTemporarySchedule": False,
            "needSend": False
        }
        
        # Act
        app_body = ScheduleDeliveryApplicationBody(**body_data)
        
        # Assert
        assert app_body.old_data is not None
        assert hasattr(app_body.old_data, 'product_order_days')
        assert app_body.old_data.product_order_days is not None  # type: ignore
        assert len(app_body.old_data.product_order_days) == 2  # type: ignore
        assert hasattr(app_body.new_data, 'product_order_days')
        assert app_body.new_data.product_order_days is not None  # type: ignore
        assert len(app_body.new_data.product_order_days) == 2  # type: ignore

    def test_application_body_serialization_with_aliases(self, application_data: dict):
        """Test ScheduleDeliveryApplicationBody serialization with field aliases."""
        # Arrange
        body_data = {
            "oldData": application_data,
            "newData": application_data,
            "supplierCode": "SUP001",
            "sdApplicationId": "APP001",
            "userUuid": "user-uuid-123",
            "isTemporarySchedule": False,
            "needSend": False
        }
        app_body = ScheduleDeliveryApplicationBody(**body_data)
        
        # Act
        serialized = app_body.model_dump(by_alias=True)
        
        # Assert
        assert "productOrderDays" in serialized["newData"]
        assert "productOrderDays" in serialized["oldData"]
        assert serialized["newData"]["productOrderDays"][0]["orderDays"] == "1"
