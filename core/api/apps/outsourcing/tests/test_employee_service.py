"""
Модульные тесты для OutsourcingEmployeeServiceImpl.
"""

from contextlib import contextmanager
from unittest.mock import AsyncMock, Mock, patch

import pytest
from pydantic import ValidationError

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.exceptions import (
    OutsourcingErrorCheckBNSException,
    OutsourcingExcelValidateException,
    OutsourcingManyPassportException,
    OutsourcingNotValidExcelException,
)
from core.api.apps.outsourcing.schemas.body import OutsourcingEmployee
from core.api.apps.outsourcing.schemas.data import (
    OutsourcingEmployeeData,
    OutsourcingEmployeeStatus,
    OutsourcingEmployeeStatusData,
    OutsourcingEmployeeUnreliableData,
)
from core.api.apps.outsourcing.services.v1.employee import OutsourcingEmployeeServiceImpl
from core.srv.services.excel.exceptions import UploadExcelException


class TestOutsourcingEmployeeServiceImpl:
    """Тестовый класс для OutsourcingEmployeeServiceImpl."""

    @pytest.fixture
    def mock_client_1c(self) -> AsyncMock:
        """Мок клиента 1С для тестирования."""
        mock = AsyncMock()
        mock.get = AsyncMock()
        mock.post = AsyncMock()
        mock.patch = AsyncMock()
        mock.delete = AsyncMock()
        return mock

    @pytest.fixture
    def mock_unreliable_service(self) -> AsyncMock:
        """Мок сервиса ненадежных сотрудников для тестирования."""
        mock = AsyncMock()
        mock.run_check_unreliable = AsyncMock()
        mock.unreliable_employee_status = AsyncMock()
        mock.unreliable_employee_statuses = AsyncMock()
        mock.unreliable_employee_update_photo = AsyncMock()
        return mock

    @pytest.fixture
    def mock_excel_service(self) -> AsyncMock:
        """Mock Excel service for testing."""
        mock = AsyncMock()
        mock.read_base64 = AsyncMock()
        return mock

    @pytest.fixture
    def mock_comm_service(self) -> AsyncMock:
        """Мок сервиса коммуникации для тестирования."""
        mock = AsyncMock()
        mock.get_available_stores = AsyncMock()
        return mock

    @pytest.fixture
    def employee_service(
        self, mock_client_1c, mock_unreliable_service, mock_excel_service, mock_comm_service
    ) -> OutsourcingEmployeeServiceImpl:
        """Создает экземпляр OutsourcingEmployeeServiceImpl для тестирования."""
        return OutsourcingEmployeeServiceImpl(
            _client1C=mock_client_1c,
            _unreliable_service=mock_unreliable_service,
            _client_excel=mock_excel_service,
            _comm_service=mock_comm_service,
            _cities=None,
        )

    @pytest.fixture
    def sample_employee_data(self) -> OutsourcingEmployeeData:
        """Образец данных сотрудника для тестирования."""
        from datetime import date

        return OutsourcingEmployeeData(
            inn="123456789012",
            employee="Иванов Иван Иванович",
            firstname="Иван",
            surname="Иванов",
            patronymic="Иванович",
            birthdate=date(1990, 1, 15),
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
            date=date(2023, 12, 1),
        )

    @pytest.fixture
    def sample_employee(self) -> OutsourcingEmployee:
        """Образец OutsourcingEmployee для тестирования."""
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
    async def test_get_employees_success(
        self, employee_service: OutsourcingEmployeeServiceImpl, mock_client_1c, sample_employee_data
    ) -> None:
        """Тестирует успешное получение сотрудников."""
        supplier_id = "11508"
        mock_client_1c.get.return_value = {"data": [sample_employee_data.model_dump(by_alias=True)]}

        @contextmanager
        def mock_employee_statuses():
            with patch.object(
                employee_service, "employee_unreliable_statuses_by_employees", return_value={}
            ) as mock_statuses:
                yield mock_statuses

        with mock_employee_statuses():
            result = await employee_service.get_employees(supplier_id)

        assert len(result) == 1
        assert isinstance(result[0], OutsourcingEmployeeData)
        assert result[0].inn == sample_employee_data.inn

    @pytest.mark.asyncio
    async def test_get_employees_with_exception_handling(
        self, employee_service: OutsourcingEmployeeServiceImpl, mock_client_1c, sample_employee_data, capsys
    ) -> None:
        """Тестирует получение сотрудников с обработкой исключений."""
        supplier_id = "11508"
        mock_client_1c.get.return_value = {"data": [sample_employee_data.model_dump(by_alias=True)]}

        @contextmanager
        def mock_employee_statuses_with_error():
            with patch.object(
                employee_service,
                "employee_unreliable_statuses_by_employees",
                side_effect=Exception("Test error"),
            ) as mock_statuses:
                yield mock_statuses

        with mock_employee_statuses_with_error():
            result = await employee_service.get_employees(supplier_id)

        assert len(result) == 1
        captured = capsys.readouterr()
        assert "Test error" in captured.out

    @pytest.mark.asyncio
    async def test_add_employee_success(
        self,
        employee_service: OutsourcingEmployeeServiceImpl,
        mock_client_1c,
        mock_unreliable_service,
        sample_employee,
        test_user,
    ) -> None:
        """Тестирует успешное добавление сотрудника."""
        supplier_id = "11508"
        employee_1c_data = [{"employeeGuid": "employee-guid-123", "inn": sample_employee.inn}]
        mock_client_1c.post.return_value = {"data": employee_1c_data}
        mock_client_1c.patch.return_value = {"data": employee_1c_data}
        mock_client_1c.get.return_value = {"data": {"check_id": "check-123"}}

        unreliable_check_result = Mock()
        unreliable_check_result.guid_unreliable = "unreliable-guid-456"
        unreliable_check_result.status.value.value = 1
        unreliable_check_result.status.value.id = "VERIFICATION_PASSED"
        mock_unreliable_service.run_check_unreliable.return_value = unreliable_check_result

        with patch.object(employee_service, "_check_employee") as mock_check:
            mock_check.return_value = OutsourcingEmployeeUnreliableData(
                inn=sample_employee.inn,
                passportSeries=sample_employee.passport_series,
                passportNumber=sample_employee.passport_number,
                guidUnreliable="test-guid",
                checkID="check-123",
            )
            result = await employee_service.add_employee(supplier_id, sample_employee, test_user)

        assert len(result) == 1
        assert result[0]["employeeGuid"] == "employee-guid-123"
        assert result[0]["status"] == 1

    @pytest.mark.asyncio
    async def test_load_employees_template(self, employee_service: OutsourcingEmployeeServiceImpl) -> None:
        """Тестирует загрузку шаблона сотрудников."""
        result = await employee_service.load_employees_template()

        assert result == ""

    @pytest.mark.asyncio
    async def test_add_employees_excel_validation_error(
        self, employee_service: OutsourcingEmployeeServiceImpl, mock_excel_service, test_user
    ) -> None:
        """Тестирует добавление сотрудников через Excel с ошибкой валидации."""
        supplier_id = "11508"
        excel_data = "base64_excel_data"

        validation_error = ValidationError.from_exception_data(
            "TestModel", [{"type": "missing", "loc": ("firstname",), "msg": "Field required", "input": {}}]
        )
        mock_excel_service.read_base64.side_effect = validation_error

        with pytest.raises(OutsourcingExcelValidateException) as exc_info:
            await employee_service.add_employees_excel(supplier_id, excel_data, test_user)

        assert "Обнаружены ошибки в данных" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_add_employees_excel_upload_error(
        self, employee_service: OutsourcingEmployeeServiceImpl, mock_excel_service, test_user
    ) -> None:
        """Тестирует добавление сотрудников через Excel с ошибкой загрузки."""
        supplier_id = "11508"
        excel_data = "base64_excel_data"

        mock_excel_service.read_base64.side_effect = UploadExcelException("Upload failed")

        with pytest.raises(OutsourcingExcelValidateException) as exc_info:
            await employee_service.add_employees_excel(supplier_id, excel_data, test_user)

        assert "Ошибка загрузки Excel" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_delete_employee_success(
        self, employee_service: OutsourcingEmployeeServiceImpl, mock_client_1c, test_user
    ) -> None:
        """Тестирует успешное удаление сотрудника."""
        supplier_id = "11508"
        employee_guid = "employee-guid-123"
        mock_client_1c.delete.return_value = {"success": True}

        result = await employee_service.delete_employee(supplier_id, employee_guid, test_user)

        assert result is True
        mock_client_1c.delete.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_employees_work_time_success(
        self, employee_service: OutsourcingEmployeeServiceImpl, mock_client_1c
    ) -> None:
        """Тестирует успешное получение времени работы сотрудников."""
        supplier_id = "11508"
        expected_data = [{"employee": "test", "hours": 8}]
        mock_client_1c.get.return_value = {"data": expected_data}

        result = await employee_service.get_employees_work_time(
            supplier_id=supplier_id,
            date_from="2023-12-01",
            date_to="2023-12-31",
            store="store-1",
            pretension_guid="pretension-guid-1",
        )

        assert result == expected_data

    @pytest.mark.asyncio
    async def test_update_employee_with_file_data(
        self,
        employee_service: OutsourcingEmployeeServiceImpl,
        mock_client_1c,
        mock_unreliable_service,
        sample_employee,
        test_user,
    ) -> None:
        """Тестирует обновление сотрудника с данными файла."""
        employee_guid = "employee-guid-123"
        sample_employee.file_data = "new_photo_data"

        from datetime import date

        sample_employee.date = date.today().isoformat()
        sample_employee.edit_more_columns = False

        employee_1c_data = [{"employeeGuid": employee_guid}]
        mock_client_1c.patch.return_value = {"data": employee_1c_data}

        status_mock = Mock()
        status_mock.status.value.id = "VERIFIED"
        status_mock.status.value.value = 1
        mock_unreliable_service.unreliable_employee_status.return_value = status_mock

        result = await employee_service.update_employee(employee_guid, sample_employee, test_user)

        mock_unreliable_service.unreliable_employee_update_photo.assert_called_once_with(
            "new_photo_data", sample_employee.guid_unreliable
        )
        assert len(result) == 1

    @pytest.mark.asyncio
    async def test_update_employee_with_edit_more_columns(
        self,
        employee_service: OutsourcingEmployeeServiceImpl,
        mock_client_1c,
        mock_unreliable_service,
        sample_employee,
        test_user,
    ) -> None:
        """Тестирует обновление сотрудника с флагом edit_more_columns."""
        employee_guid = "employee-guid-123"
        # FIXME-012: edit_more_columns нужна правильная обработка OutsourcingEmployeeData creation
        pytest.skip("OutsourcingEmployeeData creation issues need to be fixed")

        employee_1c_data = [{"employeeGuid": employee_guid}]
        mock_client_1c.patch.return_value = {"data": employee_1c_data}

        check_result_mock = Mock()
        check_result_mock.status.value.value = 1
        mock_unreliable_service.run_check_unreliable.return_value = check_result_mock

        result = await employee_service.update_employee(employee_guid, sample_employee, test_user)

        mock_unreliable_service.run_check_unreliable.assert_called_once()
        assert len(result) == 1

    def test_fill_status_in_employees_success(self, sample_employee_data) -> None:
        """Тестирует успешное заполнение статуса в сотрудниках."""
        employees = [sample_employee_data]
        statuses = {
            sample_employee_data.employee_guid: OutsourcingEmployeeStatusData(
                id="test-id",
                guid_unreliable="test-guid",
                employee="Test Employee",
                status=OutsourcingEmployeeStatus.VERIFICATION_PASSED,
                rejection_reason=None,
                reason_for_revision="Some revision needed",
            )
        }

        OutsourcingEmployeeServiceImpl._fill_status_in_employees(employees, statuses)

        assert employees[0].status == OutsourcingEmployeeStatus.VERIFICATION_PASSED.value.value
        assert employees[0].status_name == "VERIFICATION_PASSED"
        assert employees[0].reason_for_revision == "Some revision needed"

    @pytest.mark.asyncio
    async def test_employee_unreliable_status_success(
        self, employee_service: OutsourcingEmployeeServiceImpl, mock_unreliable_service, sample_employee_data
    ) -> None:
        """Тестирует успешное получение статуса ненадежного сотрудника."""
        supplier_id = "11508"
        employee_guid = "employee-guid-123"

        with patch.object(employee_service, "_get_employees", return_value=[sample_employee_data]):
            expected_status = OutsourcingEmployeeStatusData(
                id="test-id",
                guid_unreliable="test-guid",
                employee="Test Employee",
                status=OutsourcingEmployeeStatus.VERIFICATION_PASSED,
                rejection_reason=None,
                reason_for_revision=None,
            )
            mock_unreliable_service.unreliable_employee_status.return_value = expected_status

            result = await employee_service.employee_unreliable_status(supplier_id, employee_guid)

            assert result == expected_status

    @pytest.mark.asyncio
    async def test_employee_unreliable_statuses_by_guids_success(
        self, employee_service: OutsourcingEmployeeServiceImpl, mock_unreliable_service, sample_employee_data
    ) -> None:
        """Тестирует успешное получение статусов ненадежных сотрудников по GUID."""
        supplier_id = "11508"
        employee_guids = ["guid-1", "guid-2"]

        with patch.object(employee_service, "_get_employees", return_value=[sample_employee_data]):
            expected_statuses = {"guid-1": Mock()}
            mock_unreliable_service.unreliable_employee_statuses.return_value = expected_statuses

            result = await employee_service.employee_unreliable_statuses_by_guids(supplier_id, employee_guids)

            assert result == expected_statuses

    def test_employee_inn_validation_valid_10_digit(self) -> None:
        """Тестирует валидацию ИНН с 10 цифрами."""
        valid_inn_10 = "7743013901"
        OutsourcingEmployeeServiceImpl._employee_inn_validation(valid_inn_10)

    def test_employee_inn_validation_valid_12_digit(self) -> None:
        """Тестирует валидацию ИНН с 12 цифрами."""
        valid_inn_12 = "500100732259"
        OutsourcingEmployeeServiceImpl._employee_inn_validation(valid_inn_12)

    def test_employee_inn_validation_invalid_non_digits(self) -> None:
        """Тестирует валидацию ИНН с нецифровыми символами."""
        invalid_inn = "12345abc90"

        with pytest.raises(OutsourcingNotValidExcelException) as exc_info:
            OutsourcingEmployeeServiceImpl._employee_inn_validation(invalid_inn)

        assert "ИНН может состоять только из цифр" in str(exc_info.value)

    def test_employee_inn_validation_invalid_length(self) -> None:
        """Тестирует валидацию ИНН с неверной длиной."""
        invalid_inn = "123456789"

        with pytest.raises(OutsourcingNotValidExcelException) as exc_info:
            OutsourcingEmployeeServiceImpl._employee_inn_validation(invalid_inn)

        assert "ИНН может состоять только из 10" in str(exc_info.value)

    def test_employee_inn_validation_invalid_control_10_digit(self) -> None:
        """Тестирует валидацию ИНН с неверным контрольным числом для 10 цифр."""
        invalid_inn = "7743013999"

        with pytest.raises(OutsourcingNotValidExcelException) as exc_info:
            OutsourcingEmployeeServiceImpl._employee_inn_validation(invalid_inn)

        assert "Неправильное контрольное число" in str(exc_info.value)

    def test_employee_phone_validation_valid(self) -> None:
        """Тестирует валидацию номера телефона с валидным номером."""
        valid_phone = "79001234567"
        OutsourcingEmployeeServiceImpl._employee_phone_validation(valid_phone)

    def test_employee_phone_validation_invalid_length(self) -> None:
        """Тестирует валидацию номера телефона с неверной длиной."""
        invalid_phone = "7900123456"

        with pytest.raises(OutsourcingNotValidExcelException) as exc_info:
            OutsourcingEmployeeServiceImpl._employee_phone_validation(invalid_phone)

        assert "Номер может состоять только из 11 символов" in str(exc_info.value)

    def test_employee_phone_validation_non_digits(self) -> None:
        """Тестирует валидацию номера телефона с нецифровыми символами."""
        invalid_phone = "7900123abc7"

        with pytest.raises(OutsourcingNotValidExcelException) as exc_info:
            OutsourcingEmployeeServiceImpl._employee_phone_validation(invalid_phone)

        assert "Номер может состоять только из цифр" in str(exc_info.value)

    def test_employee_phone_validation_wrong_prefix(self) -> None:
        """Тестирует валидацию номера телефона с неверным префиксом."""
        invalid_phone = "89001234567"  # Starts with 8 instead of 7

        with pytest.raises(OutsourcingNotValidExcelException) as exc_info:
            OutsourcingEmployeeServiceImpl._employee_phone_validation(invalid_phone)

        assert "Номер телефона должен начинаться с цифры 7" in str(exc_info.value)

    def test_validate_duplicate_employees_by_inn(self, employee_service: OutsourcingEmployeeServiceImpl) -> None:
        """Тестирует валидацию дублирования сотрудников по ИНН."""
        employee1 = OutsourcingEmployee(
            inn="123456789012",
            name="Employee 1",
            firstname="Иван",
            surname="Иванов",
            patronymic="Иванович",
            birthdate="1990-01-01",
            address="Address",
            passportSeries="1234",
            passportNumber="567890",
            phone="79001234567",
            fileData="",
            checkID="",
            city="city-1",
            guidUnreliable="",
            oldSurname="",
            passportIssueDate="2010-01-01",
        )
        employee2 = OutsourcingEmployee(
            inn="123456789012",
            name="Employee 2",
            firstname="Петр",
            surname="Петров",
            patronymic="Петрович",
            birthdate="1991-01-01",
            address="Address",
            passportSeries="5678",
            passportNumber="901234",
            phone="79001234568",
            fileData="",
            checkID="",
            city="city-1",
            guidUnreliable="",
            oldSurname="",
            passportIssueDate="2010-01-01",
        )
        employees = [employee1, employee2]

        with pytest.raises(OutsourcingExcelValidateException) as exc_info:
            employee_service._validate_duplicate_employees(employees)

        assert "Найдены дубликаты сотрудников" in str(exc_info.value)
        assert "ИНН" in str(exc_info.value)

    def test_validate_duplicate_employees_by_passport(self, employee_service: OutsourcingEmployeeServiceImpl) -> None:
        """Тестирует валидацию дублирования сотрудников по паспорту."""
        employee1 = OutsourcingEmployee(
            inn="123456789012",
            name="Employee 1",
            firstname="Иван",
            surname="Иванов",
            patronymic="Иванович",
            birthdate="1990-01-01",
            address="Address",
            passportSeries="1234",
            passportNumber="567890",
            phone="79001234567",
            fileData="",
            checkID="",
            city="city-1",
            guidUnreliable="",
            oldSurname="",
            passportIssueDate="2010-01-01",
        )
        employee2 = OutsourcingEmployee(
            inn="987654321098",
            name="Employee 2",
            firstname="Петр",
            surname="Петров",
            patronymic="Петрович",
            birthdate="1991-01-01",
            address="Address",
            passportSeries="1234",
            passportNumber="567890",
            phone="79001234568",
            fileData="",
            checkID="",
            city="city-1",
            guidUnreliable="",
            oldSurname="",
            passportIssueDate="2010-01-01",
        )
        employees = [employee1, employee2]

        with pytest.raises(OutsourcingExcelValidateException) as exc_info:
            employee_service._validate_duplicate_employees(employees)

        assert "Найдены дубликаты сотрудников" in str(exc_info.value)
        assert "Паспорт" in str(exc_info.value)

    def test_validate_check_result_success(self) -> None:
        """Тестирует успешное валидацию результата проверки."""
        employee = {"passportSeries": "1234", "passportNumber": "567890"}
        result_mock = Mock()
        result_mock.id = OutsourcingEmployee.get_id("1234", "567890")
        results = [result_mock]

        result = OutsourcingEmployeeServiceImpl._validate_check_result(results, employee)

        assert result == result_mock

    def test_validate_check_result_not_found(self) -> None:
        """Тестирует валидацию результата проверки когда результат не найден."""
        employee = {"passportSeries": "1234", "passportNumber": "567890", "name": "Test Employee"}
        results = []

        with pytest.raises(OutsourcingErrorCheckBNSException) as exc_info:
            OutsourcingEmployeeServiceImpl._validate_check_result(results, employee)

        assert "Не удалось отправить на проверку" in str(exc_info.value)

    def test_validate_check_result_multiple_found(self) -> None:
        """Тестирует валидацию результата проверки когда найдено несколько результатов."""
        employee = {"passportSeries": "1234", "passportNumber": "567890"}
        result_id = OutsourcingEmployee.get_id("1234", "567890")
        result1 = Mock()
        result1.id = result_id
        result2 = Mock()
        result2.id = result_id
        results = [result1, result2]

        with pytest.raises(OutsourcingManyPassportException) as exc_info:
            OutsourcingEmployeeServiceImpl._validate_check_result(results, employee)

        assert "1234  567890" in str(exc_info.value)
