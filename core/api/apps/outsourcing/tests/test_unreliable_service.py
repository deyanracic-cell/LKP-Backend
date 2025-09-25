"""
Модульные тесты для OutsourcingUnreliableServiceImpl.
"""

from unittest.mock import AsyncMock

import pytest

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.schemas.body import OutsourcingEmployee
from core.api.apps.outsourcing.schemas.data import (
    OutsourcingEmployeeData,
    OutsourcingEmployeeStatus,
    OutsourcingEmployeeStatusData,
)
from core.api.apps.outsourcing.services.v1.unreliable import OutsourcingUnreliableServiceImpl


class TestOutsourcingUnreliableServiceImpl:
    """Тестовый класс для OutsourcingUnreliableServiceImpl."""

    @pytest.fixture
    def mock_client_unreliable(self) -> AsyncMock:
        """Мок-клиент ненадежности для тестирования."""
        mock = AsyncMock()
        mock.post = AsyncMock()
        return mock

    @pytest.fixture
    def unreliable_service(self, mock_client_unreliable) -> OutsourcingUnreliableServiceImpl:
        """Создать экземпляр OutsourcingUnreliableServiceImpl для тестирования."""
        return OutsourcingUnreliableServiceImpl(_client_unreliable=mock_client_unreliable)

    @pytest.fixture
    def sample_employee_data(self) -> OutsourcingEmployeeData:
        """Пример данных сотрудника для тестирования."""
        return OutsourcingEmployeeData(
            inn="123456789012",
            employee="Иванов Иван Иванович",
            firstname="Иван",
            surname="Иванов",
            patronymic="Иванович",
            birthdate="1990-01-15",
            address="г. Москва, ул. Тестовая, д. 1",
            passportSeries="1234",
            passportNumber="567890",
            phone="79001234567",
            city="Москва",
            cityGuid="city-guid-1",
            guidUnreliable="unreliable-guid-123",
            passportIssueDate="2010-05-20",
            checkID="check-id-123",
            employeeGuid="employee-guid-123",
            date="2023-12-01",
        )

    @pytest.fixture
    def sample_employee(self) -> OutsourcingEmployee:
        """Пример OutsourcingEmployee для тестирования."""
        return OutsourcingEmployee(
            inn="123456789012",
            name="Иванов Иван Иванович",
            firstname="Иван",
            surname="Иванов",
            patronymic="Иванович",
            birthdate="1990-01-15",
            address="г. Москва, ул. Тестовая, д. 1",
            passportSeries="1234",
            passportNumber="567890",
            phone="79001234567",
            fileData="base64encodedphoto",
            checkID="check-id-123",
            city="city-guid-1",
            guidUnreliable="unreliable-guid-123",
            oldSurname="Петров",
            passportIssueDate="2010-05-20",
        )

    @pytest.fixture
    def test_user(self) -> User:
        """Фикстура тестового пользователя."""
        return User(
            login="test_user",
            hashed_password="hashed_password",
            email="test@example.com",
            name="Test User",
            services=["outsourcing"],
            suppliers=["11508"],
            current_supplier={"id": "11508", "name": "Test Supplier"},
            phone="+79001234567",
            not_use_phone=False,
            UUID="test-user-uuid",
        )

    @pytest.mark.asyncio
    async def test_unreliable_employee_status_success(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
        sample_employee_data,
    ) -> None:
        """Тест успешного получения статуса ненадежности сотрудника."""
        status_response = {
            "Статус": "одобрен",
            "ПричинаОтказа": "",
            "reason_for_revision": "",
        }
        mock_client_unreliable.post.return_value = status_response

        result = await unreliable_service.unreliable_employee_status(sample_employee_data)

        assert isinstance(result, OutsourcingEmployeeStatusData)
        assert result.guid_unreliable == sample_employee_data.guid_unreliable
        assert result.employee == sample_employee_data.employee
        assert result.status == OutsourcingEmployeeStatus.VERIFICATION_PASSED

    @pytest.mark.asyncio
    async def test_unreliable_employee_status_rejection(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
        sample_employee_data,
    ) -> None:
        """Тест статуса ненадежности сотрудника с отказом."""
        status_response = {
            "Статус": "отказ",
            "ПричинаОтказа": "Проблемы с документами",
            "reason_for_revision": "",
        }
        mock_client_unreliable.post.return_value = status_response

        result = await unreliable_service.unreliable_employee_status(sample_employee_data)

        assert result.status == OutsourcingEmployeeStatus.REJECTION
        assert result.rejection_reason == "Проблемы с документами"

    @pytest.mark.asyncio
    async def test_unreliable_employee_status_revision(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
        sample_employee_data,
    ) -> None:
        """Тест статуса ненадежности сотрудника с необходимостью доработки."""
        status_response = {
            "Статус": "отправлено на доработку",
            "ПричинаОтказа": "",
            "reason_for_revision": "Нужны дополнительные документы",
        }
        mock_client_unreliable.post.return_value = status_response

        result = await unreliable_service.unreliable_employee_status(sample_employee_data)

        assert result.status == OutsourcingEmployeeStatus.REVISION
        assert result.reason_for_revision == "Нужны дополнительные документы"

    @pytest.mark.asyncio
    async def test_unreliable_employee_statuses_success(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
        sample_employee_data,
    ) -> None:
        """Тест успешного получения статусов ненадежности сотрудников."""
        employees = [sample_employee_data]
        statuses_response = {
            "data": [
                {
                    "uuid": sample_employee_data.guid_unreliable,
                    "Статус": "благонадежный",
                    "ПричинаОтказа": "",
                    "reason_for_revision": "",
                }
            ]
        }
        mock_client_unreliable.post.return_value = statuses_response

        result = await unreliable_service.unreliable_employee_statuses(employees)

        assert isinstance(result, dict)
        assert sample_employee_data.employee_guid in result
        status_data = result[sample_employee_data.employee_guid]
        assert isinstance(status_data, OutsourcingEmployeeStatusData)
        assert status_data.status == OutsourcingEmployeeStatus.VERIFICATION_PASSED

    @pytest.mark.asyncio
    async def test_unreliable_employee_statuses_empty_employees(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
    ) -> None:
        """Тест статусов ненадежности сотрудников с пустым списком сотрудников."""
        employees = []
        mock_client_unreliable.post.return_value = {"data": []}

        result = await unreliable_service.unreliable_employee_statuses(employees)

        assert isinstance(result, dict)
        assert len(result) == 0

    @pytest.mark.asyncio
    async def test_run_check_unreliable_success(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
        sample_employee,
        test_user,
    ) -> None:
        """Тест успешного выполнения проверки ненадежности."""
        check_response = {
            "uuid": "new-unreliable-guid",
            "Статус": "одобрен",
            "ПричинаОтказа": None,
            "reason_for_revision": None,
        }
        mock_client_unreliable.post.return_value = check_response

        result = await unreliable_service.run_check_unreliable(test_user, sample_employee)

        assert isinstance(result, OutsourcingEmployeeStatusData)
        assert result.guid_unreliable == "new-unreliable-guid"
        assert result.status == OutsourcingEmployeeStatus.VERIFICATION_PASSED
        assert result.employee == f"{sample_employee.firstname} {sample_employee.surname} {sample_employee.patronymic}"

    @pytest.mark.asyncio
    async def test_run_check_unreliable_with_rejection(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
        sample_employee,
        test_user,
    ) -> None:
        """Тест проверки ненадежности с результатом отказа."""
        check_response = {
            "uuid": "rejected-guid",
            "Статус": "неблагонадежный",
            "ПричинаОтказа": "Негативная история",
            "reason_for_revision": None,
        }
        mock_client_unreliable.post.return_value = check_response

        result = await unreliable_service.run_check_unreliable(test_user, sample_employee)

        assert result.status == OutsourcingEmployeeStatus.REJECTION
        assert result.rejection_reason == "Негативная история"

    def test_get_status_reason_with_data(self, unreliable_service: OutsourcingUnreliableServiceImpl) -> None:
        """Тест get_status_reason с данными о статусе."""
        status_data = {
            "Статус": "критический",
            "ПричинаОтказа": "Причина отказа",
            "reason_for_revision": "Причина доработки",
        }

        result = unreliable_service.get_status_reason(status_data)

        assert result["status"] == OutsourcingEmployeeStatus.VERIFICATION_PASSED
        assert result["rejection_reason"] == "Причина отказа"
        assert result["reason_for_revision"] == "Причина доработки"

    def test_get_status_reason_with_empty_data(self, unreliable_service: OutsourcingUnreliableServiceImpl) -> None:
        """Тест get_status_reason с пустыми данными о статусе."""
        status_data = None

        result = unreliable_service.get_status_reason(status_data)

        assert result["status"] == OutsourcingEmployeeStatus.UNKNOWN
        assert result["rejection_reason"] == ""
        assert result["reason_for_revision"] == ""

    def test_get_employee_status_approved(self, unreliable_service: OutsourcingUnreliableServiceImpl) -> None:
        """Тест _get_employee_status с одобренным статусом."""
        unreliable_res = {"Статус": "одобрен"}

        result = unreliable_service._get_employee_status(unreliable_res)

        assert result == OutsourcingEmployeeStatus.VERIFICATION_PASSED

    def test_get_employee_status_rejection(self, unreliable_service: OutsourcingUnreliableServiceImpl) -> None:
        """Тест _get_employee_status с статусом отказа."""
        unreliable_res = {"Статус": "отказ"}

        result = unreliable_service._get_employee_status(unreliable_res)

        assert result == OutsourcingEmployeeStatus.REJECTION

    def test_get_employee_status_waiting(self, unreliable_service: OutsourcingUnreliableServiceImpl) -> None:
        """Тест _get_employee_status с статусом ожидания."""
        unreliable_res = {"Статус": "ожидает проверки"}

        result = unreliable_service._get_employee_status(unreliable_res)

        assert result == OutsourcingEmployeeStatus.WAITING_CHECKING

    def test_get_employee_status_revision(self, unreliable_service: OutsourcingUnreliableServiceImpl) -> None:
        """Тест _get_employee_status с статусом доработки."""
        unreliable_res = {"Статус": "отправлено на доработку"}

        result = unreliable_service._get_employee_status(unreliable_res)

        assert result == OutsourcingEmployeeStatus.REVISION

    def test_get_employee_status_unknown(self, unreliable_service: OutsourcingUnreliableServiceImpl) -> None:
        """Тест _get_employee_status с неизвестным статусом."""
        unreliable_res = {"Статус": "неизвестный статус"}

        result = unreliable_service._get_employee_status(unreliable_res)

        assert result == OutsourcingEmployeeStatus.UNKNOWN

    def test_get_employee_status_no_status_field(self, unreliable_service: OutsourcingUnreliableServiceImpl) -> None:
        """Тест _get_employee_status без поля статуса."""
        unreliable_res = {"other_field": "value"}

        result = unreliable_service._get_employee_status(unreliable_res)

        assert result == OutsourcingEmployeeStatus.UNKNOWN

    def test_get_employee_status_empty_response(self, unreliable_service: OutsourcingUnreliableServiceImpl) -> None:
        """Тест _get_employee_status с пустым ответом."""
        result = unreliable_service._get_employee_status(None)

        assert result == OutsourcingEmployeeStatus.UNKNOWN

    def test_get_employee_status_alternative_field_name(
        self, unreliable_service: OutsourcingUnreliableServiceImpl
    ) -> None:
        """Тест _get_employee_status с альтернативным именем поля статуса."""
        unreliable_res = {"status": "благонадежный"}

        result = unreliable_service._get_employee_status(unreliable_res)

        assert result == OutsourcingEmployeeStatus.VERIFICATION_PASSED

    def test_get_employee_status_case_insensitive(self, unreliable_service: OutsourcingUnreliableServiceImpl) -> None:
        """Тест _get_employee_status с сопоставлением без учета регистра."""
        unreliable_res = {"Статус": "ОТКАЗ"}

        result = unreliable_service._get_employee_status(unreliable_res)

        assert result == OutsourcingEmployeeStatus.REJECTION

    @pytest.mark.asyncio
    async def test_unreliable_employee_update_photo_success(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
    ) -> None:
        """Тест успешного обновления фотографии."""
        photo = "base64_photo_data"
        guid = "employee-guid-123"
        mock_client_unreliable.post.return_value = {"success": True}

        result = await unreliable_service.unreliable_employee_update_photo(photo, guid)

        mock_client_unreliable.post.assert_called_once_with("updatephoto", {"uuid": guid, "foto": photo})
        assert result is None

    @pytest.mark.asyncio
    async def test_unreliable_employee_update_photo_no_response(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
    ) -> None:
        """Тест обновления фотографии без ответа."""
        photo = "base64_photo_data"
        guid = "employee-guid-123"
        mock_client_unreliable.post.return_value = None

        result = await unreliable_service.unreliable_employee_update_photo(photo, guid)

        assert result is None

    @pytest.mark.asyncio
    async def test_create_status_data_with_matching_uuid(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        sample_employee_data,
    ) -> None:
        """Тест _create_status_data с соответствующим UUID."""
        statuses_data = [
            {
                "uuid": sample_employee_data.guid_unreliable,
                "Статус": "одобрен",
                "ПричинаОтказа": "",
                "reason_for_revision": "",
            }
        ]

        result = await unreliable_service._create_status_data(sample_employee_data, statuses_data)

        assert isinstance(result, OutsourcingEmployeeStatusData)
        assert result.guid_unreliable == sample_employee_data.guid_unreliable
        assert result.status == OutsourcingEmployeeStatus.VERIFICATION_PASSED

    @pytest.mark.asyncio
    async def test_create_status_data_with_no_matching_uuid(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        sample_employee_data,
    ) -> None:
        """Тест _create_status_data без соответствующего UUID."""
        statuses_data = [
            {
                "uuid": "different-uuid",
                "Статус": "одобрен",
                "ПричинаОтказа": "",
                "reason_for_revision": "",
            }
        ]

        result = await unreliable_service._create_status_data(sample_employee_data, statuses_data)

        assert isinstance(result, OutsourcingEmployeeStatusData)
        assert result.status == OutsourcingEmployeeStatus.UNKNOWN

    @pytest.mark.asyncio
    async def test_unreliable_employee_statuses_data_success(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
    ) -> None:
        """Тест успешного _unreliable_employee_statuses_data."""
        guids = ["guid1", "guid2", "guid3"]
        expected_response = {"data": [{"uuid": "guid1"}, {"uuid": "guid2"}]}
        mock_client_unreliable.post.return_value = expected_response

        result = await unreliable_service._unreliable_employee_statuses_data(guids)

        assert result == expected_response["data"]
        mock_client_unreliable.post.assert_called_once_with(
            "stafinfolist", {"data": [{"uuid": "guid1"}, {"uuid": "guid2"}, {"uuid": "guid3"}]}
        )

    @pytest.mark.asyncio
    async def test_unreliable_employee_statuses_data_with_empty_guids(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
    ) -> None:
        """Тест _unreliable_employee_statuses_data с отфильтрованными пустыми GUID."""
        guids = ["guid1", "", "guid3", None]
        expected_response = {"data": []}
        mock_client_unreliable.post.return_value = expected_response

        await unreliable_service._unreliable_employee_statuses_data(guids)

        # Должно отфильтровать пустые и None значения
        mock_client_unreliable.post.assert_called_once_with(
            "stafinfolist", {"data": [{"uuid": "guid1"}, {"uuid": "guid3"}]}
        )

    @pytest.mark.asyncio
    async def test_unreliable_employee_statuses_data_by_checkid_success(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
    ) -> None:
        """Тест успешного _unreliable_employee_statuses_data_by_checkid."""
        data = [
            {"guid": "guid1", "checkID": "check1"},
            {"guid": "guid2", "checkID": "check2"},
            {"guid": "", "checkID": "check3"},  # Должно быть отфильтровано
        ]
        expected_response = {"data": [{"uuid": "guid1"}, {"uuid": "guid2"}]}
        mock_client_unreliable.post.return_value = expected_response

        result = await unreliable_service._unreliable_employee_statuses_data_by_checkid(data)

        assert result == expected_response["data"]
        mock_client_unreliable.post.assert_called_once_with(
            "stafinfolist",
            {
                "data": [
                    {"uuid": "guid1", "CheckID": "check1"},
                    {"uuid": "guid2", "CheckID": "check2"},
                ]
            },
        )

    @pytest.mark.asyncio
    async def test_unreliable_employee_status_data_success(
        self,
        unreliable_service: OutsourcingUnreliableServiceImpl,
        mock_client_unreliable,
    ) -> None:
        """Тест успешного _unreliable_employee_status_data."""
        guid = "test-guid"
        checkid = "test-checkid"
        expected_response = {"Статус": "одобрен"}
        mock_client_unreliable.post.return_value = expected_response

        result = await unreliable_service._unreliable_employee_status_data(guid, checkid)

        assert result == expected_response
        mock_client_unreliable.post.assert_called_once_with("stafinfo", {"uuid": guid, "CheckID": checkid})
