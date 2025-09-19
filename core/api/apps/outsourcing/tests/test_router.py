"""
Модульные тесты для эндпоинтов роутера аутсорсинга.
"""

from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.schemas.body import (
    OutsourcingApplicationAddDayBody,
    OutsourcingApplicationAddRowBody,
    OutsourcingApplicationCompleteBody,
)
from core.api.apps.outsourcing.services.v1.services import OutsourcingEmployeeService, OutsourcingService


class TestOutsourcingRouter:
<<<<<<< HEAD
    """Тестовый класс для эндпоинтов роутера outsourcing."""
=======
    """Тестовый класс для эндпоинтов роутера аутсорсинга."""
>>>>>>> develop

    @pytest.fixture
    def mock_outsourcing_service(self) -> AsyncMock:
        """Мок сервиса аутсорсинга для тестирования."""
        mock = AsyncMock(spec=OutsourcingService)
        mock.get_outsourcing_statistic = AsyncMock()
        mock.get_applications = AsyncMock()
        mock.get_application_day_employees = AsyncMock()
        mock.add_application_row = AsyncMock()
        mock.add_application_day = AsyncMock()
        mock.get_employees_work_type = AsyncMock()
        mock.add_application_complete = AsyncMock()
        return mock

    @pytest.fixture
    def mock_employee_service(self) -> AsyncMock:
        """Мок сервиса сотрудников для тестирования."""
        mock = AsyncMock(spec=OutsourcingEmployeeService)
        mock.employee_unreliable_status = AsyncMock()
        mock.get_employees_work_time = AsyncMock()
        return mock

    @pytest.fixture
    def mock_get_user(self, test_user: User) -> AsyncMock:
        """Мок зависимости get_user."""
        mock = AsyncMock(return_value=test_user)
        return mock

    @pytest.fixture
    def simple_test_client(self) -> TestClient:
        """Простой тестовый клиент без сложности внедрения зависимостей."""
        app = FastAPI()
<<<<<<< HEAD
        # добавляем базовые маршруты для тестирования без инъекции зависимостей
=======
        # Добавляем базовые маршруты для тестирования без внедрения зависимостей
>>>>>>> develop
        from core.api.apps.outsourcing.routers.outsourcing import v1_0

        app.include_router(v1_0, prefix="/api/v1.0/outsourcing")
        return TestClient(app)

    def test_api_get_outsourcing_statistic_success(
        self,
        test_client: TestClient,
        sample_statistic_data: dict,
    ) -> None:
<<<<<<< HEAD
        """Тест успешного получения статистики outsourcing."""
=======
        """Тест успешного получения статистики аутсорсинга."""
>>>>>>> develop
        supplier_id = "11508"

        response = test_client.get(f"/api/v1.0/outsourcing/statistic/{supplier_id}")

        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data
<<<<<<< HEAD
        # проверяем что базовая структура корректна
=======
>>>>>>> develop

    def test_api_get_outsourcing_statistic_error(
        self,
        test_client: TestClient,
    ) -> None:
<<<<<<< HEAD
        """Test outsourcing statistics retrieval with error."""
=======
        """Тест получения статистики аутсорсинга с ошибкой."""
>>>>>>> develop
        supplier_id = "invalid-supplier"

        response = test_client.get(f"/api/v1.0/outsourcing/statistic/{supplier_id}")

        assert response.status_code == 200  # API возвращает 200 даже для ошибок
        response_data = response.json()
        assert "messages" in response_data
<<<<<<< HEAD
        # FIXME-016: Обработка ошибок нуждается в улучшении - должен возвращать правильные HTTP коды ошибок
=======
        # FIXME-016: Обработка ошибок нуждается в улучшении - должна возвращать правильные HTTP-коды ошибок
>>>>>>> develop

    def test_api_applications_success(
        self,
        test_client: TestClient,
    ) -> None:
<<<<<<< HEAD
        """Test successful retrieval of applications."""
=======
        """Тест успешного получения заявок."""
>>>>>>> develop
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"
        stores = "1,2,3"

        response = test_client.get(f"/api/v1.0/outsourcing/applications/{supplier_id}/{date_from}/{date_to}/{stores}")

        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_add_application_row_success(
        self,
        test_client: TestClient,
        sample_application_add_row_body: OutsourcingApplicationAddRowBody,
    ) -> None:
<<<<<<< HEAD
        """Test successful addition of application row."""
=======
        """Тест успешного добавления строки заявки."""
>>>>>>> develop
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"

<<<<<<< HEAD
        # сериализуем с правильной обработкой алиасов
=======
        # Сериализация с правильной обработкой алиасов
>>>>>>> develop
        body_dict = sample_application_add_row_body.model_dump(by_alias=True)

        response = test_client.post(
            f"/api/v1.0/outsourcing/applications/{supplier_id}/{date_from}/{date_to}", json=body_dict
        )

        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_add_application_day_success(
        self,
        test_client: TestClient,
        sample_application_add_day_body: OutsourcingApplicationAddDayBody,
    ) -> None:
<<<<<<< HEAD
        """Test successful addition of application day."""
=======
        """Тест успешного добавления дня заявки."""
>>>>>>> develop
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"

<<<<<<< HEAD
=======
        # Сериализация с правильной обработкой алиасов
>>>>>>> develop
        body_dict = sample_application_add_day_body.model_dump(by_alias=True)

        response = test_client.post(
            f"/api/v1.0/outsourcing/applications/day/{supplier_id}/{date_from}/{date_to}", json=body_dict
        )

        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_get_status_unreliable_employee_success(
        self,
        test_client: TestClient,
    ) -> None:
<<<<<<< HEAD
        """Test successful retrieval of employee unreliable status."""
=======
        """Тест успешного получения статуса ненадежности сотрудника."""
>>>>>>> develop
        supplier_id = "11508"
        employee_guid = "employee-guid-1"

        response = test_client.get(
            f"/api/v1.0/outsourcing/applications/{supplier_id}/employees/{employee_guid}/unreliable/status"
        )

        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_employees_work_type_success(
        self,
        test_client: TestClient,
    ) -> None:
<<<<<<< HEAD
        """Test successful retrieval of employees work types."""

=======
        """Тест успешного получения типов работ сотрудников."""
>>>>>>> develop
        response = test_client.get("/api/v1.0/outsourcing/work_type")

        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_complete_application_success(
        self,
        test_client: TestClient,
        sample_application_complete_body: OutsourcingApplicationCompleteBody,
    ) -> None:
<<<<<<< HEAD
        """Test successful application completion."""
        supplier_id = "11508"

        # сериализуем с правильной обработкой алиасов
=======
        """Тест успешного завершения заявки."""
        supplier_id = "11508"

        # Сериализация с правильной обработкой алиасов
>>>>>>> develop
        body_dict = sample_application_complete_body.model_dump(by_alias=True)

        response = test_client.post(f"/api/v1.0/outsourcing/applications/complete_work/{supplier_id}", json=body_dict)

        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_employees_work_time_success(
        self,
        test_client: TestClient,
    ) -> None:
<<<<<<< HEAD
        """Test successful retrieval of employees work time."""
=======
        """Тест успешного получения рабочего времени сотрудников."""
>>>>>>> develop
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"
        store = "store-1"

        response = test_client.get(
            f"/api/v1.0/outsourcing/employees/work_time/{supplier_id}/{date_from}/{date_to}/{store}"
        )

        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    def test_api_application_day_employees_success(
        self,
        test_client: TestClient,
    ) -> None:
<<<<<<< HEAD
        """Test successful retrieval of application day employees."""
=======
        """Тест успешного получения сотрудников заявки на день."""
>>>>>>> develop
        supplier_id = "11508"
        date_start = "2023-12-01"
        date_end = "2023-12-01"
        store = "store-1"
        direction = "direction-1"
        type_work = "work-type-1"
        guid_task = "task-guid"
        gender = "ANY"

        response = test_client.get(
            f"/api/v1.0/outsourcing/application/employees/{supplier_id}/{date_start}/{date_end}/{store}/{direction}/"
            f"{type_work}/{guid_task}/{gender}"
        )

        assert response.status_code == 200
        response_data = response.json()
        assert "data" in response_data
        assert "resultCode" in response_data
        assert "messages" in response_data

    # FIXME-017: Эндпоинты роутера не валидируют параметры пути правильно
<<<<<<< HEAD
    # отсутствует валидация формата supplier_id и других параметров пути
=======
    # Отсутствует валидация формата supplier_id и других параметров пути
>>>>>>> develop
    def test_invalid_supplier_id_format(
        self,
        test_client: TestClient,
    ) -> None:
<<<<<<< HEAD
        """Test endpoint with invalid supplier_id format."""
        # test with invalid supplier_id
=======
        """Тест эндпоинта с некорректным форматом supplier_id."""
        # тест с некорректным supplier_id
>>>>>>> develop
        supplier_id = "invalid-supplier-id"

        response = test_client.get(f"/api/v1.0/outsourcing/statistic/{supplier_id}")

<<<<<<< HEAD
        # Currently accepts any string, should validate format
        # этот тест документирует текущее поведение, которое может потребовать исправления
        assert response.status_code == 200

    # FIXME-018: Ответы об ошибках используют статус код 200 вместо правильных HTTP кодов ошибок
    # должен возвращать 400 для клиентских ошибок, 500 для серверных ошибок
=======
        # Проверка - в настоящее время принимает любую строку, должен валидировать формат
        # Этот тест документирует текущее поведение, которое может потребовать исправления
        assert response.status_code == 200

    # FIXME-018: Ответы об ошибках используют код состояния 200 вместо правильных HTTP-кодов ошибок
    # Должны возвращать 400 для ошибок клиента, 500 для ошибок сервера
>>>>>>> develop
    def test_error_response_status_codes(
        self,
        test_client: TestClient,
    ) -> None:
<<<<<<< HEAD
        """Тест что ответы об ошибках используют соответствующие HTTP статус коды."""
=======
        """Тест того, что ответы об ошибках используют соответствующие HTTP-коды состояния."""
>>>>>>> develop
        supplier_id = "invalid"

        response = test_client.get(f"/api/v1.0/outsourcing/statistic/{supplier_id}")

<<<<<<< HEAD
        # в настоящее время возвращает 200, должен возвращать 400 или 500
        assert response.status_code == 200  # это проблематично - должен быть код ошибки
=======
        #  в настоящее время возвращает 200, должен возвращать 400 или 500
        assert response.status_code == 200  # Это проблематично - должен быть код ошибки
>>>>>>> develop
        response_data = response.json()
        assert "messages" in response_data
