"""Unit-тесты для routes модуля регистрации.

Запуск:
    python -m pytest core/api/apps/registration/tests/test_routes.py -v

Запуск с отчетом о покрытии:
    python -m pytest core/api/apps/registration/tests/test_routes.py --cov=core --cov-report=html \
    --cov-report=term --cov-config=.coveragerc --junit-xml=junit.xml
"""

from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from core.api.apps.registration.containers import RegistrationContainer
from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.routes import v1_0 as registration_router
from core.api.apps.registration.service_v1 import RegistrationService


@pytest.fixture
def mock_registration_service():
    """Мок для RegistrationService"""
    service = MagicMock(spec=RegistrationService)
    service.get_legitimacy_list = AsyncMock()
    service.get_partner_types = AsyncMock()
    service.get_services = AsyncMock()
    service.get_wares_groups = AsyncMock()
    service.get_data_by_inn = AsyncMock()
    service.get_bank_info = AsyncMock()
    service.check_supplier_exists = AsyncMock()
    return service


@pytest.fixture
def test_container(mock_registration_service) -> RegistrationContainer:
    """Test container с замоканными сервисами"""
    container = RegistrationContainer()
    # Override provider с моком
    container.registration_service.override(mock_registration_service)
    return container


@pytest.fixture
def test_app(test_container):
    """Тестовое FastAPI приложение с замоканными зависимостями"""
    app = FastAPI()

    # Set up the test container
    app.containers = {"registration": test_container}

    # Подключаем router
    app.include_router(registration_router, prefix="/api/v1.0/registration", tags=["registration"])

    # Wire the container
    test_container.wire(packages=["core.api.apps.registration.routes"])

    return app


@pytest.fixture
def test_client(test_app):
    """Тестовый клиент FastAPI"""
    return TestClient(test_app)


class TestRegistrationRoutes:
    """Unit-тесты для routes регистрации"""

    def test_api_get_legitimacy_list_success(self, test_client, mock_registration_service):
        """Тест успешного получения списка легитимности через API"""
        # Arrange
        expected_data = [
            {
                "id": "507f1f77bcf86cd799439011",
                "name": "Лицензия на деятельность",
                "html": "<p>Текст лицензии</p>",
                "priority": 1,
            },
            {
                "id": "507f1f77bcf86cd799439012",
                "name": "Сертификат качества",
                "html": "<p>Текст сертификата</p>",
                "priority": 2,
            },
        ]
        mock_registration_service.get_legitimacy_list.return_value = expected_data

        # Act
        response = test_client.get("/api/v1.0/registration/legitimacy")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert "resultCode" in response_data
        assert response_data["resultCode"] == 0  # 0 = success
        assert "data" in response_data
        assert len(response_data["data"]) == 2

        assert response_data["data"][0]["id"] == "507f1f77bcf86cd799439011"
        assert response_data["data"][0]["name"] == "Лицензия на деятельность"
        assert response_data["data"][0]["html"] == "<p>Текст лицензии</p>"
        assert response_data["data"][0]["priority"] == 1

        assert response_data["data"][1]["id"] == "507f1f77bcf86cd799439012"
        assert response_data["data"][1]["name"] == "Сертификат качества"
        assert response_data["data"][1]["html"] == "<p>Текст сертификата</p>"
        assert response_data["data"][1]["priority"] == 2

        mock_registration_service.get_legitimacy_list.assert_called_once()

    def test_api_get_legitimacy_list_empty(self, test_client, mock_registration_service):
        """Тест получения пустого списка легитимности через API"""
        # Arrange
        mock_registration_service.get_legitimacy_list.return_value = []

        # Act
        response = test_client.get("/api/v1.0/registration/legitimacy")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 0  # 0 = success
        assert response_data["data"] == []

        mock_registration_service.get_legitimacy_list.assert_called_once()

    def test_api_get_legitimacy_list_registration_exception(self, test_client, mock_registration_service):
        """Тест обработки RegistrationException в API"""
        # Arrange
        error_messages = ["Ошибка при получении данных из БД"]
        mock_registration_service.get_legitimacy_list.side_effect = RegistrationException(*error_messages)

        # Act
        response = test_client.get("/api/v1.0/registration/legitimacy")

        # Assert
        assert response.status_code == 200  # API возвращает 200 с error response
        response_data = response.json()

        assert response_data["resultCode"] == 1  # 1 = error
        assert "messages" in response_data
        assert response_data["messages"] == error_messages

        mock_registration_service.get_legitimacy_list.assert_called_once()

    def test_api_get_legitimacy_list_general_exception(self, test_client, mock_registration_service):
        """Тест обработки общего исключения в API"""
        # Arrange
        error_message = "Unexpected error"
        mock_registration_service.get_legitimacy_list.side_effect = Exception(error_message)

        # Act
        response = test_client.get("/api/v1.0/registration/legitimacy")

        # Assert
        assert response.status_code == 200  # API возвращает 200 с error response
        response_data = response.json()

        assert response_data["resultCode"] == 1  # 1 = error
        assert "messages" in response_data
        assert response_data["messages"] == [error_message]

        mock_registration_service.get_legitimacy_list.assert_called_once()

    def test_api_get_legitimacy_list_no_query_params(self, test_client, mock_registration_service):
        """Тест что endpoint не требует query параметров"""
        # Arrange
        expected_data = [{"id": "test", "name": "Test", "html": "Test", "priority": 1}]
        mock_registration_service.get_legitimacy_list.return_value = expected_data

        # Act
        response = test_client.get("/api/v1.0/registration/legitimacy")

        # Assert
        assert response.status_code == 200
        mock_registration_service.get_legitimacy_list.assert_called_once_with()  # Без параметров

    def test_api_get_legitimacy_list_response_structure(self, test_client, mock_registration_service):
        """Тест структуры ответа API"""
        # Arrange
        test_data = [{"id": "test-id", "name": "Test Name", "html": "<div>Test HTML</div>", "priority": 5}]
        mock_registration_service.get_legitimacy_list.return_value = test_data

        # Act
        response = test_client.get("/api/v1.0/registration/legitimacy")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        # Проверяем обязательные поля в ответе
        required_fields = ["resultCode", "messages", "data"]
        for field in required_fields:
            assert field in response_data, f"Поле '{field}' отсутствует в ответе"

        # Проверяем структуру данных
        if response_data["data"]:
            item = response_data["data"][0]
            required_item_fields = ["id", "name", "html", "priority"]
            for field in required_item_fields:
                assert field in item, f"Поле '{field}' отсутствует в элементе данных"

    def test_api_get_partner_types_success(self, test_client, mock_registration_service):
        """Тест успешного получения типов партнеров через API"""
        # Arrange
        expected_data = [{"code": "supplier", "name": "Поставщик"}, {"code": "outsourcing", "name": "Аутсорсинг"}]
        mock_registration_service.get_partner_types.return_value = expected_data

        # Act
        response = test_client.get("/api/v1.0/registration/partner_types")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 0
        assert len(response_data["data"]) == 2
        assert response_data["data"][0]["code"] == "supplier"
        assert response_data["data"][0]["name"] == "Поставщик"

        mock_registration_service.get_partner_types.assert_called_once()

    def test_api_get_partner_types_exception(self, test_client, mock_registration_service):
        """Тест обработки исключения при получении типов партнеров"""
        # Arrange
        error_messages = ["Ошибка при получении типов партнеров"]
        mock_registration_service.get_partner_types.side_effect = RegistrationException(*error_messages)

        # Act
        response = test_client.get("/api/v1.0/registration/partner_types")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 1
        assert response_data["messages"] == error_messages

        mock_registration_service.get_partner_types.assert_called_once()

    def test_api_get_services_success(self, test_client, mock_registration_service):
        """Тест успешного получения сервисов через API"""
        # Arrange
        expected_data = [
            {"code": "service1", "title": "Сервис 1", "description": "Описание 1"},
            {"code": "service2", "title": "Сервис 2", "description": "Описание 2"},
        ]
        mock_registration_service.get_services.return_value = expected_data

        # Act
        response = test_client.get("/api/v1.0/registration/services")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 0
        assert len(response_data["data"]) == 2
        assert response_data["data"][0]["code"] == "service1"
        assert response_data["data"][0]["title"] == "Сервис 1"

        mock_registration_service.get_services.assert_called_once()

    def test_api_get_services_exception(self, test_client, mock_registration_service):
        """Тест обработки исключения при получении сервисов"""
        # Arrange
        error_messages = ["Ошибка при получении сервисов"]
        mock_registration_service.get_services.side_effect = RegistrationException(*error_messages)

        # Act
        response = test_client.get("/api/v1.0/registration/services")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 1
        assert response_data["messages"] == error_messages

        mock_registration_service.get_services.assert_called_once()

    def test_api_get_wares_groups_success(self, test_client, mock_registration_service):
        """Тест успешного получения групп товаров через API"""
        # Arrange
        expected_data = [
            {
                "segments": ["SEGMENT1"],
                "group_code": 1,
                "group_id": "1",
                "group_name": "Group 1",
                "payment_deferment": 30,
            },
            {"segments": ["SEGMENT2"], "group_code": 2, "group_id": "2", "group_name": "Group 2"},
        ]
        mock_registration_service.get_wares_groups.return_value = expected_data

        # Act
        response = test_client.get("/api/v1.0/registration/wares_groups")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 0
        assert len(response_data["data"]) == 2
        assert response_data["data"][0]["groupCode"] == 1  # camelCase из-за alias
        assert response_data["data"][0]["groupName"] == "Group 1"
        assert response_data["data"][0]["paymentDeferment"] == 30
        assert response_data["data"][1]["paymentDeferment"] is None  # Optional field defaults to None

        mock_registration_service.get_wares_groups.assert_called_once()

    def test_api_get_wares_groups_empty(self, test_client, mock_registration_service):
        """Тест получения пустого списка групп товаров"""
        # Arrange
        mock_registration_service.get_wares_groups.return_value = []

        # Act
        response = test_client.get("/api/v1.0/registration/wares_groups")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 0
        assert response_data["data"] == []

        mock_registration_service.get_wares_groups.assert_called_once()

    def test_api_get_wares_groups_external_api_error(self, test_client, mock_registration_service):
        """Тест обработки ошибки внешнего API в получении групп товаров"""
        # Arrange
        error_messages = ["External API error: status 500"]
        mock_registration_service.get_wares_groups.side_effect = RegistrationException(*error_messages)

        # Act
        response = test_client.get("/api/v1.0/registration/wares_groups")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 1
        assert response_data["messages"] == error_messages

        mock_registration_service.get_wares_groups.assert_called_once()

    def test_api_get_wares_groups_invalid_data_format(self, test_client, mock_registration_service):
        """Тест обработки ошибки неправильного формата данных"""
        # Arrange
        error_messages = ["Invalid data format from external API"]
        mock_registration_service.get_wares_groups.side_effect = RegistrationException(*error_messages)

        # Act
        response = test_client.get("/api/v1.0/registration/wares_groups")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 1
        assert response_data["messages"] == error_messages

        mock_registration_service.get_wares_groups.assert_called_once()

    def test_api_get_wares_groups_general_exception(self, test_client, mock_registration_service):
        """Тест обработки общего исключения при получении групп товаров"""
        # Arrange
        error_message = "Unexpected database error"
        mock_registration_service.get_wares_groups.side_effect = Exception(error_message)

        # Act
        response = test_client.get("/api/v1.0/registration/wares_groups")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 1
        assert "messages" in response_data
        assert response_data["messages"] == [error_message]

        mock_registration_service.get_wares_groups.assert_called_once()

    def test_api_get_partner_info_by_inn_success(self, test_client, mock_registration_service):
        """Тест успешного получения информации о партнере по ИНН"""
        # Arrange
        inn = "1234567890"
        expected_data = {"short_name": "ООО Тест", "address": "г. Москва, ул. Тестовая, д. 1", "is_supplier": True}
        mock_registration_service.get_data_by_inn.return_value = expected_data

        # Act
        response = test_client.get(f"/api/v1.0/registration/info/inn/{inn}")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 0
        # Данные приходят в camelCase формате из-за конвертации в схеме
        assert response_data["data"]["shortName"] == "ООО Тест"
        assert response_data["data"]["isSupplier"] is True

        mock_registration_service.get_data_by_inn.assert_called_once_with(inn)

    def test_api_get_partner_info_by_inn_not_found(self, test_client, mock_registration_service):
        """Тест случая когда партнер по ИНН не найден"""
        # Arrange
        inn = "1234567890"
        mock_registration_service.get_data_by_inn.return_value = None

        # Act
        response = test_client.get(f"/api/v1.0/registration/info/inn/{inn}")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 0
        assert response_data["data"] is None

        mock_registration_service.get_data_by_inn.assert_called_once_with(inn)

    def test_api_get_partner_info_by_inn_exception(self, test_client, mock_registration_service):
        """Тест обработки исключения при получении информации по ИНН"""
        # Arrange
        inn = "1234567890"
        error_messages = ["Ошибка при получении данных по ИНН"]
        mock_registration_service.get_data_by_inn.side_effect = RegistrationException(*error_messages)

        # Act
        response = test_client.get(f"/api/v1.0/registration/info/inn/{inn}")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 1
        assert response_data["messages"] == error_messages

        mock_registration_service.get_data_by_inn.assert_called_once_with(inn)

    def test_api_get_bank_info_by_bic_success(self, test_client, mock_registration_service):
        """Тест успешного получения информации о банке по БИК"""
        # Arrange
        bic = "044525225"
        expected_data = {"name": {"short": "СБЕРБАНК"}, "bic": "044525225"}
        mock_registration_service.get_bank_info.return_value = expected_data

        # Act
        response = test_client.get(f"/api/v1.0/registration/info/bank?bic={bic}")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 0
        assert response_data["data"]["data"]["bic"] == "044525225"

        mock_registration_service.get_bank_info.assert_called_once_with(bic=bic, inn=None)

    def test_api_get_bank_info_by_inn_success(self, test_client, mock_registration_service):
        """Тест успешного получения информации о банке по ИНН"""
        # Arrange
        inn = "7707083893"
        expected_data = {"name": {"short": "СБЕРБАНК"}, "inn": "7707083893"}
        mock_registration_service.get_bank_info.return_value = expected_data

        # Act
        response = test_client.get(f"/api/v1.0/registration/info/bank?inn={inn}")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 0
        assert response_data["data"]["data"]["inn"] == "7707083893"

        mock_registration_service.get_bank_info.assert_called_once_with(bic=None, inn=inn)

    def test_api_get_bank_info_not_found(self, test_client, mock_registration_service):
        """Тест случая когда банк не найден"""
        # Arrange
        bic = "123456789"
        mock_registration_service.get_bank_info.return_value = None

        # Act
        response = test_client.get(f"/api/v1.0/registration/info/bank?bic={bic}")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 1
        assert "Банк не найден" in response_data["messages"]

        mock_registration_service.get_bank_info.assert_called_once_with(bic=bic, inn=None)

    def test_api_get_bank_info_no_params(self, test_client, mock_registration_service):
        """Тест обработки случая без параметров БИК и ИНН"""
        # Act
        response = test_client.get("/api/v1.0/registration/info/bank")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 1
        assert "Необходимо указать БИК или ИНН банка" in response_data["messages"]

        mock_registration_service.get_bank_info.assert_not_called()

    def test_api_check_supplier_exists_by_email_success(self, test_client, mock_registration_service):
        """Тест успешной проверки существования поставщика по email"""
        # Arrange
        email = "test@example.com"
        # FIXME-003: CheckSupplierExistsResponseData ожидает Dict[str, bool], но API может возвращать и строки
        expected_data = {"status": True}  # Изменено: убрал supplier_id так как схема ожидает только bool значения
        mock_registration_service.check_supplier_exists.return_value = expected_data

        # Act
        response = test_client.get(f"/api/v1.0/registration/check_supplier?email={email}")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 0
        assert response_data["data"]["status"] is True

        mock_registration_service.check_supplier_exists.assert_called_once_with(inn=None, email=email, phone=None)

    def test_api_check_supplier_exists_by_inn_phone_success(self, test_client, mock_registration_service):
        """Тест успешной проверки существования поставщика по ИНН и телефону"""
        # Arrange
        inn = "1234567890"
        phone = "+79001234567"
        phone_encoded = "%2B79001234567"  # URL кодированная версия телефона с +
        expected_data = {"status": False}
        mock_registration_service.check_supplier_exists.return_value = expected_data

        # Act
        response = test_client.get(f"/api/v1.0/registration/check_supplier?inn={inn}&phone={phone_encoded}")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 0
        assert response_data["data"]["status"] is False

        mock_registration_service.check_supplier_exists.assert_called_once_with(inn=inn, email=None, phone=phone)

    def test_api_check_supplier_exists_no_params(self, test_client, mock_registration_service):
        """Тест обработки случая без необходимых параметров"""
        # Act
        response = test_client.get("/api/v1.0/registration/check_supplier")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 1
        assert "Необходимо указать email или ИНН и телефон поставщика" in response_data["messages"]

        mock_registration_service.check_supplier_exists.assert_not_called()

    def test_api_check_supplier_exists_exception(self, test_client, mock_registration_service):
        """Тест обработки исключения при проверке существования поставщика"""
        # Arrange
        email = "test@example.com"
        error_messages = ["Ошибка API"]
        mock_registration_service.check_supplier_exists.side_effect = RegistrationException(*error_messages)

        # Act
        response = test_client.get(f"/api/v1.0/registration/check_supplier?email={email}")

        # Assert
        assert response.status_code == 200
        response_data = response.json()

        assert response_data["resultCode"] == 1
        assert response_data["messages"] == error_messages

        mock_registration_service.check_supplier_exists.assert_called_once_with(inn=None, email=email, phone=None)
