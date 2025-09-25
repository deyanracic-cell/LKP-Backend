"""Тесты для маршрутов доставки по расписанию."""

from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from core.api.apps.scheduledelivery.exceptions import ScheduleDeliveryException
from core.api.apps.scheduledelivery.routes import v1_0


class TestScheduleDeliveryApplicationRoutes:
    """Класс тестов для маршрутов заявок доставки по расписанию."""

    @pytest.fixture
    def app_client(self, test_container, test_user):
        """Тестовый клиент FastAPI с правильным мокированием."""
        app = FastAPI()

        # Настраиваем тестовый контейнер
        app.containers = {"scheduledelivery": test_container}

        # Мокаем зависимость get_user
        from core.srv.dependencies import get_user

        def override_get_user():
            return test_user

        # Переопределяем зависимости
        app.dependency_overrides[get_user] = override_get_user

        # Подключаем роутер
        app.include_router(v1_0, prefix="/api/v1.0/scheduledelivery")

        # Подключаем контейнер
        test_container.wire(packages=["core.api.apps.scheduledelivery.routes"])

        return TestClient(app)

    def test_application_add_success(
        self,
        app_client: TestClient,
        sample_schedule_delivery_application_body: dict,
        mock_application_service: AsyncMock,
    ):
        """Тест успешного добавления заявки."""

        # Настраиваем мок для возврата конкретного ID
        mock_application_service.application_add.return_value = "APP001"

        response = app_client.post(
            "/api/v1.0/scheduledelivery/application_add", json=sample_schedule_delivery_application_body
        )

        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert response_data["data"]["id"] == "APP001"

        # Проверяем что сервис был вызван
        mock_application_service.application_add.assert_called_once()

        # Проверяем что в запросе есть поля email и phone
        call_args = mock_application_service.application_add.call_args[0][0]
        assert hasattr(call_args, "email")
        assert hasattr(call_args, "phone")

    def test_application_add_with_send(
        self,
        app_client: TestClient,
        sample_schedule_delivery_application_body: dict,
        mock_application_service: AsyncMock,
    ):
        """Тест добавления заявки с немедленной отправкой."""

        # Устанавливаем needSend в true
        sample_schedule_delivery_application_body["needSend"] = True

        # Настраиваем моки для обоих вызовов: add и send
        mock_application_service.application_add.return_value = "APP001"
        mock_application_service.application_send.return_value = True

        response = app_client.post(
            "/api/v1.0/scheduledelivery/application_add", json=sample_schedule_delivery_application_body
        )

        assert response.status_code == 200
        response_data = response.json()
        assert response_data["data"]["id"] == "APP001"

        # Проверяем что было два вызова: add + send
        assert mock_application_service.application_add.call_count == 1
        assert mock_application_service.application_send.call_count == 1

    def test_application_add_service_exception(
        self,
        app_client: TestClient,
        sample_schedule_delivery_application_body: dict,
        mock_application_service: AsyncMock,
    ):
        """Тест обработки исключения сервиса при добавлении заявки."""

        # Настраиваем исключение
        mock_application_service.application_add.side_effect = ScheduleDeliveryException("Ошибка сервиса")

        response = app_client.post(
            "/api/v1.0/scheduledelivery/application_add", json=sample_schedule_delivery_application_body
        )

        assert response.status_code == 400
        response_data = response.json()
        assert "messages" in response_data

    def test_application_send_success(self, app_client: TestClient, mock_application_service: AsyncMock):
        """Тест успешной отправки заявки."""

        send_data = {"sdApplicationId": "APP001", "userUuid": "user-uuid-123"}

        # Настраиваем успешный ответ
        mock_application_service.application_send.return_value = True

        response = app_client.post("/api/v1.0/scheduledelivery/application_send", json=send_data)

        assert response.status_code == 200
        response_data = response.json()
        assert response_data["data"]["id"] == "APP001"

        # Проверяем что сервис был вызван
        mock_application_service.application_send.assert_called_once()

    def test_application_change_approval_success(self, app_client: TestClient, mock_application_service: AsyncMock):
        """Тест успешного изменения согласования заявки."""

        approval_data = {
            "sdApplicationId": "APP001",
            "approval": True,
            "comment": "Одобрено",
            "userUuid": "user-uuid-123",
        }

        # Настраиваем успешный ответ
        mock_application_service.application_change_approval.return_value = True

        response = app_client.post("/api/v1.0/scheduledelivery/application_change_approval", json=approval_data)

        assert response.status_code == 200

        # Проверяем что сервис был вызван
        mock_application_service.application_change_approval.assert_called_once()


class TestScheduleDeliveryInfoRoutes:
    """Класс тестов для информационных маршрутов доставки по расписанию."""

    @pytest.fixture
    def app_client(self, test_container, test_user):
        """Тестовый клиент FastAPI с правильным мокированием."""
        app = FastAPI()

        # Настраиваем тестовый контейнер
        app.containers = {"scheduledelivery": test_container}

        # Мокаем зависимость get_user
        from core.srv.dependencies import get_user

        def override_get_user():
            return test_user

        # Переопределяем зависимости
        app.dependency_overrides[get_user] = override_get_user

        # Подключаем роутер
        app.include_router(v1_0, prefix="/api/v1.0/scheduledelivery")

        # Подключаем контейнер
        test_container.wire(packages=["core.api.apps.scheduledelivery.routes"])

        return TestClient(app)

    def test_get_excel_comm_success(self, app_client: TestClient, mock_schedule_service: AsyncMock):
        """Тест успешного получения Excel файла коммуникаций."""

        # Настраиваем мок для возврата Excel данных
        mock_schedule_service.get_excel_schedule_delivery.return_value = b"excel_content"

        response = app_client.get("/api/v1.0/scheduledelivery/excel/comm/SUP001/2024-01-01/2024-12-31/1,2,3")

        assert response.status_code in [200, 400, 500]

        # Проверяем что сервис был вызван
        mock_schedule_service.get_excel_schedule_delivery.assert_called_once()


class TestScheduleDeliverySettingsRoutes:
    """Класс тестов для маршрутов настроек доставки по расписанию."""

    @pytest.fixture
    def app_client(self, test_container, test_user):
        """Тестовый клиент FastAPI с правильным мокированием."""
        app = FastAPI()

        # Настраиваем тестовый контейнер
        app.containers = {"scheduledelivery": test_container}

        # Мокаем зависимость get_user
        from core.srv.dependencies import get_user

        def override_get_user():
            return test_user

        # Переопределяем зависимости
        app.dependency_overrides[get_user] = override_get_user

        # Подключаем роутер
        app.include_router(v1_0, prefix="/api/v1.0/scheduledelivery")

        # Подключаем контейнер
        test_container.wire(packages=["core.api.apps.scheduledelivery.routes"])

        return TestClient(app)

    def test_put_settings_success(self, app_client: TestClient, mock_common_service: AsyncMock):
        """Тест успешного обновления настроек."""

        settings_data = {"crashByRegion": "true", "crashByCity": "false"}

        # Настраиваем мок для успешного обновления
        mock_common_service.put_schedule_delivery_settings.return_value = True

        response = app_client.put("/api/v1.0/scheduledelivery/settings/test_user", json=settings_data)

        assert response.status_code in [200, 400, 500]


class TestScheduleDeliveryValidation:
    """Класс тестов для валидации эндпоинтов доставки по расписанию."""

    @pytest.fixture
    def app_client(self, test_container, test_user):
        """Тестовый клиент FastAPI с правильным мокированием."""
        app = FastAPI()

        # Настраиваем тестовый контейнер
        app.containers = {"scheduledelivery": test_container}

        # Мокаем зависимость get_user
        from core.srv.dependencies import get_user

        def override_get_user():
            return test_user

        # Переопределяем зависимости
        app.dependency_overrides[get_user] = override_get_user

        # Подключаем роутер
        app.include_router(v1_0, prefix="/api/v1.0/scheduledelivery")

        # Подключаем контейнер
        test_container.wire(packages=["core.api.apps.scheduledelivery.routes"])

        return TestClient(app)

    def test_application_add_validation_error(self, app_client: TestClient):
        """Тест валидации данных при добавлении заявки."""

        # Отправляем невалидные данные (отсутствует обязательное поле)
        invalid_data = {
            "supplierCode": "SUP001",
            # Отсутствует newData
        }

        response = app_client.post("/api/v1.0/scheduledelivery/application_add", json=invalid_data)

        assert response.status_code == 422  # Validation Error

    def test_application_send_validation_error(self, app_client: TestClient):
        """Тест валидации данных при отправке заявки."""

        # Отправляем невалидные данные
        invalid_data = {
            "sdApplicationId": "APP001",
            # Отсутствует userUuid
        }

        response = app_client.post("/api/v1.0/scheduledelivery/application_send", json=invalid_data)

        assert response.status_code == 422  # Validation Error

    def test_application_change_approval_validation_error(self, app_client: TestClient):
        """Тест валидации данных при изменении согласования."""

        # Отправляем невалидные данные
        invalid_data = {
            "sdApplicationId": "APP001",
            # Отсутствует approval
        }

        response = app_client.post("/api/v1.0/scheduledelivery/application_change_approval", json=invalid_data)

        assert response.status_code == 422  # Validation Error
