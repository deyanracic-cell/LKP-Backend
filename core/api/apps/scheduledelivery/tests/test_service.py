"""Тесты для сервисов доставки по расписанию."""

from unittest.mock import AsyncMock, Mock

import pytest

from core.api.apps.scheduledelivery.exceptions import ScheduleDeliveryException
from core.api.apps.scheduledelivery.schemas.body import (
    ScheduleDeliveryApplicationBody,
    ScheduleDeliveryChgApprovalApplicationBody,
    ScheduleDeliverySendApplicationBody,
)
from core.api.apps.scheduledelivery.service_v1 import (
    ApplicationService,
    CommonService,
    ConditionService,
    ScheduleService,
)


class TestApplicationService:
    """Класс тестов для ApplicationService."""

    @pytest.fixture
    def mock_client1c_container(self):
        """Мок client1c контейнер."""
        container = Mock()
        client = AsyncMock()
        container.service.return_value = client
        return container

    @pytest.fixture
    def application_service(self, mock_client1c_container):
        """ApplicationService экземпляр с моками зависимостей."""
        return ApplicationService(mock_client1c_container)

    @pytest.fixture
    def sample_application_body(self, sample_schedule_delivery_application_body):
        """Пример данных заявки как Pydantic модель."""
        return ScheduleDeliveryApplicationBody(**sample_schedule_delivery_application_body)

    async def test_application_add_success(
        self, application_service: ApplicationService, sample_application_body: ScheduleDeliveryApplicationBody
    ):
        """Тест успешного добавления заявки."""

        # Мокируем успешный ответ от 1С
        mock_response = {"data": "APP001", "error": False}
        application_service._ApplicationService__client1C.post.return_value = mock_response

        result = await application_service.application_add(sample_application_body)

        assert result == "APP001"
        application_service._ApplicationService__client1C.post.assert_called_once()

        # Проверяем что URL и данные корректные
        call_args = application_service._ApplicationService__client1C.post.call_args
        assert "scheduleDelivery/applicationAdd" in call_args[0][0]

        # Проверяем что запрос содержит поля email и phone
        request_data = call_args[0][1]
        assert "email" in request_data
        assert "phone" in request_data
        assert request_data["email"] == "test@example.com"
        assert request_data["phone"] == "+7-900-123-45-67"

    async def test_application_add_with_none_email_phone(
        self, application_service: ApplicationService, sample_schedule_delivery_application_body: dict
    ):
        """Тест добавления заявки с None email и phone."""

        # Удаляем email и phone из данных
        del sample_schedule_delivery_application_body["email"]
        del sample_schedule_delivery_application_body["phone"]

        application_body = ScheduleDeliveryApplicationBody(**sample_schedule_delivery_application_body)

        # Мокируем успешный ответ от 1С
        mock_response = {"data": "APP002", "error": False}
        application_service._ApplicationService__client1C.post.return_value = mock_response

        result = await application_service.application_add(application_body)

        assert result == "APP002"

        # Проверяем что email и phone включены но как None
        call_args = application_service._ApplicationService__client1C.post.call_args
        request_data = call_args[0][1]
        assert "email" in request_data
        assert "phone" in request_data
        assert request_data["email"] is None
        assert request_data["phone"] is None

    async def test_application_add_error_response(
        self, application_service: ApplicationService, sample_application_body: ScheduleDeliveryApplicationBody
    ):
        """Тест добавления заявки с ошибкой от 1С."""

        # Мокируем ошибочный ответ от 1С
        mock_response = {"error": True, "messages": ["Error message from 1C"]}
        application_service._ApplicationService__client1C.post.return_value = mock_response

        with pytest.raises(ScheduleDeliveryException) as exc_info:
            await application_service.application_add(sample_application_body)

        assert "Error message from 1C" in exc_info.value.args

    async def test_application_add_no_data(
        self, application_service: ApplicationService, sample_application_body: ScheduleDeliveryApplicationBody
    ):
        """Тест добавления заявки без данных в ответе."""

        # Мокируем ответ без поля data
        mock_response = {"error": False}
        application_service._ApplicationService__client1C.post.return_value = mock_response

        with pytest.raises(ScheduleDeliveryException) as exc_info:
            await application_service.application_add(sample_application_body)

        assert "при получении данных произошла ошибка" in str(exc_info.value.args)

    async def test_application_send_success(self, application_service: ApplicationService):
        """Тест успешной отправки заявки."""

        send_body = ScheduleDeliverySendApplicationBody(sdApplicationId="APP001", userUuid="user-123")

        # Мокируем успешный ответ от 1С
        mock_response = {"error": False}
        application_service._ApplicationService__client1C.post.return_value = mock_response

        result = await application_service.application_send(send_body)

        assert result is True
        application_service._ApplicationService__client1C.post.assert_called_once()

        # Проверяем URL
        call_args = application_service._ApplicationService__client1C.post.call_args
        assert "scheduleDelivery/applicationSend" in call_args[0][0]

    async def test_application_send_error(self, application_service: ApplicationService):
        """Тест отправки заявки с ошибкой."""

        send_body = ScheduleDeliverySendApplicationBody(sdApplicationId="APP001", userUuid="user-123")

        # Мокируем ошибочный ответ от 1С
        mock_response = {"error": True, "messages": ["Send failed"]}
        application_service._ApplicationService__client1C.post.return_value = mock_response

        with pytest.raises(ScheduleDeliveryException) as exc_info:
            await application_service.application_send(send_body)

        assert "Send failed" in exc_info.value.args

    async def test_application_change_approval_success(self, application_service: ApplicationService):
        """Тест успешного изменения согласования заявки."""

        approval_body = ScheduleDeliveryChgApprovalApplicationBody(
            sdApplicationId="APP001", approval=True, comment="Approved", userUuid="user-123"
        )

        # Мокируем успешный ответ от 1С
        mock_response = {"error": False, "data": True}
        application_service._ApplicationService__client1C.post.return_value = mock_response

        result = await application_service.application_change_approval(approval_body)

        assert result is True
        application_service._ApplicationService__client1C.post.assert_called_once()

        # Проверяем URL
        call_args = application_service._ApplicationService__client1C.post.call_args
        assert "scheduleDelivery/applicationChangeApproval" in call_args[0][0]

    async def test_get_schedule_delivery_applications(self, application_service: ApplicationService):
        """Тест получения заявок доставки по расписанию."""

        # Мокируем ответ от 1С
        mock_response = {
            "data": [{"id": "APP001", "status": "pending"}, {"id": "APP002", "status": "approved"}],
            "error": False,
        }
        application_service._ApplicationService__client1C.get.return_value = mock_response

        result = await application_service.get_schedule_delivery_applications(
            supplier_id="SUP001", user_uuid="user-123"
        )

        assert len(result) == 2
        assert result[0]["id"] == "APP001"
        application_service._ApplicationService__client1C.get.assert_called_once()

    def test_validate_method_with_valid_data(self, application_service: ApplicationService):
        """Тест _validate метод с валидными данными."""

        valid_content = {"data": "some_data", "error": False}

        # Не должно вызывать исключение
        application_service._validate(valid_content)

    def test_validate_method_with_error(self, application_service: ApplicationService):
        """Тест _validate метод с ошибкой."""

        error_content = {"error": True, "messages": ["Test error"]}

        with pytest.raises(ScheduleDeliveryException) as exc_info:
            application_service._validate(error_content)

        assert "Test error" in exc_info.value.args

    def test_validate_method_with_none_data(self, application_service: ApplicationService):
        """Тест _validate метод с None данными."""

        content_with_no_data = {"error": False}

        with pytest.raises(ScheduleDeliveryException) as exc_info:
            application_service._validate(content_with_no_data)

        assert "при получении данных произошла ошибка" in str(exc_info.value.args)

    def test_validate_error_method_with_valid_data(self, application_service: ApplicationService):
        """Тест _validate_error метод с валидными данными."""

        valid_content = {"error": False}

        # Не должно вызывать исключение
        application_service._validate_error(valid_content)

    def test_validate_error_method_with_error(self, application_service: ApplicationService):
        """Test _validate_error method with error."""

        error_content = {"error": True, "messages": ["Test error"]}

        with pytest.raises(ScheduleDeliveryException) as exc_info:
            application_service._validate_error(error_content)

        assert "Test error" in exc_info.value.args

    def test_add_parameter_method(self, application_service: ApplicationService):
        """Тест _add_parameter helper метод."""

        params = {}

        # Тест с валидным значением
        result = application_service._add_parameter("test_key", "test_value", params)
        assert result["test_key"] == "test_value"

        # Тест с None/empty значением
        result = application_service._add_parameter("empty_key", None, result)
        assert "empty_key" not in result


class TestScheduleService:
    """Класс тестов для ScheduleService."""

    @pytest.fixture
    def mock_client1c_container(self):
        """Mock client1c container."""
        container = Mock()
        client = AsyncMock()
        container.service.return_value = client
        return container

    @pytest.fixture
    def schedule_service(self, mock_client1c_container):
        """ScheduleService экземпляр с моками зависимостей."""
        return ScheduleService(mock_client1c_container)

    async def test_get_schedule_delivery_success(self, schedule_service: ScheduleService):
        """Тест успешной получения расписания доставки."""

        mock_response = {"data": [{"id": "1", "schedule": "daily"}], "error": False}
        schedule_service._ScheduleService__client1C.get.return_value = mock_response

        result = await schedule_service.get_schedule_delivery(
            supplier_id="SUP001", date_from="2024-01-01", date_to="2024-12-31", stores="1,2,3"
        )

        assert len(result) == 1
        assert result[0]["id"] == "1"


class TestConditionService:
    """Класс тестов для ConditionService."""

    @pytest.fixture
    def mock_client1c_container(self):
        """Мок client1c контейнер."""
        container = Mock()
        client = AsyncMock()
        container.service.return_value = client
        return container

    @pytest.fixture
    def condition_service(self, mock_client1c_container):
        """ConditionService экземпляр с моками зависимостей."""
        return ConditionService(mock_client1c_container)

    async def test_get_schedule_delivery_conditions_success(self, condition_service: ConditionService):
        """Тест успешной получения условий доставки по расписанию."""

        mock_response = {"data": [{"id": "1", "condition": "weekly"}], "error": False}
        condition_service._ConditionService__client1C.get.return_value = mock_response

        result = await condition_service.get_schedule_delivery_conditions(
            supplier_id="SUP001", stores="1,2,3", temporary_or_regular="regular"
        )

        assert len(result) == 1
        assert result[0]["id"] == "1"


class TestCommonService:
    """Класс тестов для CommonService."""

    @pytest.fixture
    def mock_client1c_container(self):
        """Мок client1c контейнер."""
        container = Mock()
        client = AsyncMock()
        container.service.return_value = client
        return container

    @pytest.fixture
    def common_service(self, mock_client1c_container):
        """CommonService экземпляр с моками зависимостей."""
        return CommonService(mock_client1c_container)

    async def test_get_available_sending_success(self, common_service: CommonService):
        """Тест успешной получения способы отправки."""

        mock_response = {"data": [{"id": "email", "name": "Email"}, {"id": "sms", "name": "SMS"}], "error": False}
        common_service._CommonService__client1C.get.return_value = mock_response

        result = await common_service.get_available_sending(supplier_id="SUP001")

        assert len(result) == 2
        assert result[0]["id"] == "email"
