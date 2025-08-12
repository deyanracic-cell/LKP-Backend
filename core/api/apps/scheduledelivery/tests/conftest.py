"""Conftest for schedule delivery tests."""
from typing import Dict, Any
import pytest
from unittest.mock import AsyncMock


@pytest.fixture
def sample_product_order_days() -> list:
    """Sample product order days data."""
    return [
        {
            "day": "Пн",
            "orderDays": "1"
        },
        {
            "day": "Чт", 
            "orderDays": "1"
        }
    ]


@pytest.fixture
def sample_schedule_delivery_application_data() -> Dict[str, Any]:
    """Sample schedule delivery application data."""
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
            {
                "day": "Пн",
                "orderDays": "1"
            }
        ],
        "deliveryDaysLine": "Пн",
        "nearestDelivery": "2024-01-15",
        "productOrderDays": [
            {
                "day": "Пн",
                "orderDays": "1"
            },
            {
                "day": "Чт", 
                "orderDays": "1"
            }
        ]
    }


@pytest.fixture
def sample_schedule_delivery_application_body() -> Dict[str, Any]:
    """Sample complete application body."""
    app_data = {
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
            {
                "day": "Пн",
                "orderDays": "1"
            }
        ],
        "deliveryDaysLine": "Пн",
        "nearestDelivery": "2024-01-15",
        "productOrderDays": [
            {
                "day": "Пн",
                "orderDays": "1"
            },
            {
                "day": "Чт", 
                "orderDays": "1"
            }
        ]
    }
    
    return {
        "oldData": app_data,
        "newData": app_data,
        "supplierCode": "SUP001",
        "sdApplicationId": "APP001",
        "userUuid": "user-uuid-123",
        "isTemporarySchedule": False,
        "needSend": False
    }


@pytest.fixture
def mock_application_service():
    """Mock application service."""
    service = AsyncMock()
    service.application_add.return_value = "APP001"
    service.application_preview.return_value = []
    service.application_send.return_value = True
    return service