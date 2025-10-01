"""
Юнит-тесты для схем доставки по расписанию.

Запуск:
    python -m pytest core/api/apps/scheduledelivery/tests/test_schemas.py -v

Запуск с отчетом о покрытии:
    python -m pytest core/api/apps/scheduledelivery/tests/test_schemas.py --cov=core \\
        --cov-report=html --cov-report=term --cov-config=.coveragerc
"""

import pytest
from pydantic import ValidationError

from core.api.apps.scheduledelivery.schemas.body import (
    ScheduleDeliveryApplicationBody,
    ScheduleDeliveryApplicationData,
    ScheduleDeliveryProductOrderDay,
)


class TestProductOrderDay:
    """Тестовый класс для схемы ProductOrderDay."""

    def test_product_order_day_valid_data(self):
        """Тест ProductOrderDay с валидными данными."""
        product_order_day = ScheduleDeliveryProductOrderDay(day="Пн", orderDays="1")

        assert product_order_day.day == "Пн"
        assert product_order_day.order_days == "1"

    def test_product_order_day_all_valid_days(self):
        """Тест ProductOrderDay со всеми валидными днями."""
        valid_days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]

        for day in valid_days:
            product_order_day = ScheduleDeliveryProductOrderDay(day=day, orderDays="1")
            assert product_order_day.day == day

    def test_product_order_day_invalid_day(self):
        """Тест ProductOrderDay с невалидным днем."""
        with pytest.raises(ValidationError) as exc_info:
            ScheduleDeliveryProductOrderDay(day="Понедельник", orderDays="1")

        assert "День должен быть одним из" in str(exc_info.value)

    def test_product_order_day_invalid_order_days_string(self):
        """Тест ProductOrderDay с невалидным order_days (нечисловая строка)."""
        with pytest.raises(ValidationError) as exc_info:
            ScheduleDeliveryProductOrderDay(day="Пн", orderDays="invalid")

        assert "Количество дней до заказа должно быть числом" in str(exc_info.value)

    def test_product_order_day_negative_order_days(self):
        """Тест ProductOrderDay с отрицательным order_days."""
        with pytest.raises(ValidationError) as exc_info:
            ScheduleDeliveryProductOrderDay(day="Пн", orderDays="-1")

        assert "Количество дней до заказа не может быть отрицательным" in str(exc_info.value)

    def test_product_order_day_valid_numeric_order_days(self):
        """Тест ProductOrderDay с различными валидными числовыми order_days."""
        valid_order_days = ["0", "1", "7", "10", "365"]

        for order_days in valid_order_days:
            product_order_day = ScheduleDeliveryProductOrderDay(day="Пн", orderDays=order_days)
            assert product_order_day.order_days == order_days

    def test_product_order_day_with_alias(self):
        """Тест создания ProductOrderDay с алиасами полей."""

        data = {"day": "Пн", "orderDays": "1"}

        product_order_day = ScheduleDeliveryProductOrderDay(**data)

        assert product_order_day.day == "Пн"
        assert product_order_day.order_days == "1"

    def test_product_order_day_model_dump(self):
        """Тест сериализации модели ProductOrderDay."""

        product_order_day = ScheduleDeliveryProductOrderDay(day="Пн", orderDays="1")

        dumped = product_order_day.model_dump(by_alias=True)

        expected = {"day": "Пн", "orderDays": "1"}
        assert dumped == expected


class TestScheduleDeliveryApplicationData:
    """Тестовый класс для схемы ScheduleDeliveryApplicationData с productOrderDays."""

    @pytest.fixture
    def base_application_data(self) -> dict:
        """Базовые данные заявки без productOrderDays."""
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
            "comment": "Тестовый комментарий",
            "deliveryDays": [{"day": "Пн", "orderDays": "1"}],
        }

    def test_application_data_with_product_order_days(self, base_application_data: dict):
        """Тест ScheduleDeliveryApplicationData с productOrderDays."""

        base_application_data["productOrderDays"] = [{"day": "Пн", "orderDays": "1"}, {"day": "Чт", "orderDays": "2"}]

        app_data = ScheduleDeliveryApplicationData(**base_application_data)

        assert app_data.product_order_days is not None
        assert len(app_data.product_order_days) == 2
        assert app_data.product_order_days[0].day == "Пн"
        assert app_data.product_order_days[0].order_days == "1"
        assert app_data.product_order_days[1].day == "Чт"
        assert app_data.product_order_days[1].order_days == "2"

    def test_application_data_without_product_order_days(self, base_application_data: dict):
        """Тест ScheduleDeliveryApplicationData без productOrderDays."""

        app_data = ScheduleDeliveryApplicationData(**base_application_data)

        assert app_data.product_order_days is None

    def test_application_data_with_empty_product_order_days(self, base_application_data: dict):
        """Тест ScheduleDeliveryApplicationData с пустым списком productOrderDays."""

        base_application_data["productOrderDays"] = []

        app_data = ScheduleDeliveryApplicationData(**base_application_data)

        assert app_data.product_order_days == []

    def test_application_data_with_invalid_product_order_days(self, base_application_data: dict):
        """Тест ScheduleDeliveryApplicationData с невалидными productOrderDays."""

        base_application_data["productOrderDays"] = [{"day": "InvalidDay", "orderDays": "1"}]

        with pytest.raises(ValidationError) as exc_info:
            ScheduleDeliveryApplicationData(**base_application_data)

        assert "День должен быть одним из" in str(exc_info.value)


class TestScheduleDeliveryApplicationBody:
    """Класс тестов для схемы ScheduleDeliveryApplicationBody."""

    @pytest.fixture
    def application_data(self) -> dict:
        """Пример данных заявки."""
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
            "comment": "Тестовый комментарий",
            "deliveryDays": [{"day": "Пн", "orderDays": "1"}],
            "productOrderDays": [{"day": "Пн", "orderDays": "1"}, {"day": "Чт", "orderDays": "1"}],
        }

    def test_application_body_with_product_order_days(self, application_data: dict):
        """Тест ScheduleDeliveryApplicationBody с productOrderDays в both old и new data."""

        body_data = {
            "oldData": application_data,
            "newData": application_data,
            "supplierCode": "SUP001",
            "sdApplicationId": "APP001",
            "userUuid": "user-uuid-123",
            "email": "test@example.com",
            "phone": "+7-900-123-45-67",
            "isTemporarySchedule": False,
            "needSend": False,
        }

        app_body = ScheduleDeliveryApplicationBody(**body_data)

        assert app_body.old_data is not None
        assert hasattr(app_body.old_data, "product_order_days")
        assert app_body.old_data.product_order_days is not None  # type: ignore
        assert len(app_body.old_data.product_order_days) == 2  # type: ignore
        assert hasattr(app_body.new_data, "product_order_days")
        assert app_body.new_data.product_order_days is not None  # type: ignore
        assert len(app_body.new_data.product_order_days) == 2  # type: ignore

    def test_application_body_serialization_with_aliases(self, application_data: dict):
        """Тест ScheduleDeliveryApplicationBody сериализации с алиасами полей."""

        body_data = {
            "oldData": application_data,
            "newData": application_data,
            "supplierCode": "SUP001",
            "sdApplicationId": "APP001",
            "userUuid": "user-uuid-123",
            "email": "test@example.com",
            "phone": "+7-900-123-45-67",
            "isTemporarySchedule": False,
            "needSend": False,
        }
        app_body = ScheduleDeliveryApplicationBody(**body_data)

        serialized = app_body.model_dump(by_alias=True)

        assert "productOrderDays" in serialized["newData"]
        assert "productOrderDays" in serialized["oldData"]
        assert serialized["newData"]["productOrderDays"][0]["orderDays"] == "1"

    def test_application_body_with_email_and_phone(self, application_data: dict):
        """Тест ScheduleDeliveryApplicationBody с email и phone полями."""

        body_data = {
            "oldData": application_data,
            "newData": application_data,
            "supplierCode": "SUP001",
            "sdApplicationId": "APP001",
            "userUuid": "user-uuid-123",
            "email": "test@example.com",
            "phone": "+7-900-123-45-67",
            "isTemporarySchedule": False,
            "needSend": False,
        }

        app_body = ScheduleDeliveryApplicationBody(**body_data)

        assert app_body.email == "test@example.com"
        assert app_body.phone == "+7-900-123-45-67"

    def test_application_body_without_email_and_phone(self, application_data: dict):
        """Тест ScheduleDeliveryApplicationBody без optional email и phone полей."""

        body_data = {
            "oldData": application_data,
            "newData": application_data,
            "supplierCode": "SUP001",
            "sdApplicationId": "APP001",
            "userUuid": "user-uuid-123",
            "isTemporarySchedule": False,
            "needSend": False,
        }

        app_body = ScheduleDeliveryApplicationBody(**body_data)

        assert app_body.email is None
        assert app_body.phone is None

    def test_application_body_serialization_includes_email_phone(self, application_data: dict):
        """Тест ScheduleDeliveryApplicationBody сериализации включает email и phone с алиасами полей."""

        body_data = {
            "oldData": application_data,
            "newData": application_data,
            "supplierCode": "SUP001",
            "sdApplicationId": "APP001",
            "userUuid": "user-uuid-123",
            "email": "test@example.com",
            "phone": "+7-900-123-45-67",
            "isTemporarySchedule": False,
            "needSend": False,
        }

        app_body = ScheduleDeliveryApplicationBody(**body_data)
        serialized = app_body.model_dump(by_alias=True)

        assert "email" in serialized
        assert "phone" in serialized
        assert serialized["email"] == "test@example.com"
        assert serialized["phone"] == "+7-900-123-45-67"
