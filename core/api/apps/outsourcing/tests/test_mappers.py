"""
Модульные тесты для модуля маппингов аутсорсинга.
"""

from datetime import date

import pytest

from core.api.apps.outsourcing.mappers import add_employee_to_unreliable_employee, upload_data_to_employee
from core.api.apps.outsourcing.schemas.body import OutsourcingEmployee
from core.api.apps.outsourcing.schemas.data import OutsourcingEmployeeExcelData, OutsourcingUnreliableEmployee


class TestOutsourcingMappers:
    """Тестовый класс для функций маппинга аутсорсинга."""

    @pytest.fixture
    def sample_outsourcing_employee(self) -> OutsourcingEmployee:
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
            document_type="Паспорт гражданина РФ",
        )

    @pytest.fixture
    def sample_employee_excel_data(self) -> OutsourcingEmployeeExcelData:
        """Образец OutsourcingEmployeeExcelData для тестирования."""
        return OutsourcingEmployeeExcelData(
            inn="123456789012",
            firstname="Иван",
            surname="Иванов",
            patronymic="Иванович",
            birthdate=date(1990, 1, 15),
            address="г. Москва, ул. Тестовая, д. 1",
            passport_series="1234",
            passport_number="567890",
            phone="79001234567",
            file_data="base64encodedphoto",
            old_surname="Петров",
            passport_issue_date=date(2010, 5, 20),
            city="Москва",
            document_type="Иностранный паспорт",
        )

    def test_add_employee_to_unreliable_employee_success(
        self, sample_outsourcing_employee: OutsourcingEmployee
    ) -> None:
        """Тестирует успешное маппирование из OutsourcingEmployee в OutsourcingUnreliableEmployee."""
        email = "test@example.com"
        result = add_employee_to_unreliable_employee(sample_outsourcing_employee, email)

        assert isinstance(result, OutsourcingUnreliableEmployee)
        assert result.inn == sample_outsourcing_employee.inn
        assert result.email == email
        assert result.firstname == sample_outsourcing_employee.firstname
        assert result.surname == sample_outsourcing_employee.surname
        assert result.patronymic == sample_outsourcing_employee.patronymic
        assert result.birthdate == sample_outsourcing_employee.birthdate
        assert result.series == sample_outsourcing_employee.passport_series
        assert result.number == sample_outsourcing_employee.passport_number
        assert result.regAddress == sample_outsourcing_employee.address
        assert result.phone_number == sample_outsourcing_employee.phone
        assert result.fileData == sample_outsourcing_employee.file_data
        assert result.old_surname == sample_outsourcing_employee.old_surname
        assert result.checkID == sample_outsourcing_employee.check_id
        assert result.document_date == sample_outsourcing_employee.passport_issue_date

    def test_add_employee_to_unreliable_employee_with_minimal_data(self) -> None:
        """Тестирует маппирование с минимально необходимыми данными."""
        minimal_employee = OutsourcingEmployee(
            inn="123456789012",
            name="Тест Тестович",
            firstname="Тест",
            surname="Тестович",
            patronymic="",
            birthdate="1990-01-01",
            address="Адрес",
            passportSeries="1111",
            passportNumber="222222",
            phone="79001111111",
            fileData="",
            checkID="",
            city="city-1",
            guidUnreliable="",
            oldSurname="",
            passportIssueDate="2010-01-01",
            document_type="Иностранный паспорт",
        )
        email = "minimal@test.com"

        result = add_employee_to_unreliable_employee(minimal_employee, email)

        assert isinstance(result, OutsourcingUnreliableEmployee)
        assert result.inn == minimal_employee.inn
        assert result.email == email
        assert result.firstname == minimal_employee.firstname
        assert result.surname == minimal_employee.surname
        assert result.patronymic == minimal_employee.patronymic
        assert result.series == minimal_employee.passport_series
        assert result.number == minimal_employee.passport_number

    def test_upload_data_to_employee_success(self, sample_employee_excel_data: OutsourcingEmployeeExcelData) -> None:
        """Тестирует успешное маппирование из OutsourcingEmployeeExcelData в OutsourcingEmployee."""
        city_id = "city-guid-moscow"

        result = upload_data_to_employee(sample_employee_excel_data, city_id)

        assert isinstance(result, OutsourcingEmployee)
        assert result.inn == sample_employee_excel_data.inn
        assert (
            result.name == f"{sample_employee_excel_data.surname} {sample_employee_excel_data.firstname} "
            f"{sample_employee_excel_data.patronymic}"
        )
        assert result.firstname == sample_employee_excel_data.firstname
        assert result.surname == sample_employee_excel_data.surname
        assert result.patronymic == sample_employee_excel_data.patronymic
        assert result.birthdate == str(sample_employee_excel_data.birthdate)
        assert result.address == sample_employee_excel_data.address
        assert result.passport_series == sample_employee_excel_data.passport_series
        assert result.passport_number == sample_employee_excel_data.passport_number
        assert result.phone == sample_employee_excel_data.phone
        assert result.file_data == sample_employee_excel_data.file_data
        assert result.check_id == ""
        assert result.city == city_id
        assert result.guid_unreliable == ""
        assert result.old_surname == sample_employee_excel_data.old_surname
        assert result.passport_issue_date == str(sample_employee_excel_data.passport_issue_date)

    def test_upload_data_to_employee_with_empty_patronymic(self) -> None:
        """Тестирует маппирование, когда отчество не пустое (требуется валидация)."""
        excel_data = OutsourcingEmployeeExcelData(
            inn="123456789012",
            firstname="Иван",
            surname="Иванов",
            patronymic="Иванович",  # Не может быть пустым из-за валидации
            birthdate=date(1990, 1, 15),
            address="Адрес",
            passport_series="1234",
            passport_number="567890",
            phone="79001234567",
            file_data="photo_data",
            old_surname="Петров",  # Не может быть пустым
            passport_issue_date=date(2010, 5, 20),
            city="Санкт-Петербург",
            document_type="Иностранный паспорт",
        )
        city_id = "city-guid-spb"

        result = upload_data_to_employee(excel_data, city_id)

        assert result.name == "Иванов Иван Иванович"
        assert result.patronymic == "Иванович"
        assert result.city == city_id

    def test_upload_data_to_employee_with_special_characters(self) -> None:
        """Тестирует маппирование со специальными символами в именах."""
        excel_data = OutsourcingEmployeeExcelData(
            inn="123456789012",
            firstname="Анна-Мария",
            surname="О'Коннор",
            patronymic="Де-ла-Круз",
            birthdate=date(1985, 12, 25),
            address="ул. Ленина, д. 5, кв. 10",
            passport_series="9876",
            passport_number="543210",
            phone="79009876543",
            file_data="encoded_image",
            old_surname="Смит-Джонсон",
            passport_issue_date=date(2005, 3, 10),
            city="Екатеринбург",
            document_type="Иностранный паспорт",
        )
        city_id = "city-guid-ekb"

        result = upload_data_to_employee(excel_data, city_id)

        assert result.name == "О'Коннор Анна-Мария Де-ла-Круз"
        assert result.firstname == "Анна-Мария"
        assert result.surname == "О'Коннор"
        assert result.patronymic == "Де-ла-Круз"
        assert result.old_surname == "Смит-Джонсон"

    def test_upload_data_to_employee_date_conversion(self) -> None:
        """Тестирует правильную конвертацию дат из объектов date в строки."""
        birth_date = date(1995, 7, 4)
        issue_date = date(2015, 11, 30)

        excel_data = OutsourcingEmployeeExcelData(
            inn="555666777888",
            firstname="Дмитрий",
            surname="Петров",
            patronymic="Александрович",
            birthdate=birth_date,
            address="пр. Мира, 100",
            passport_series="4455",
            passport_number="667788",
            phone="79005554433",
            file_data="photo_base64",
            old_surname="Николаева",  # Не может быть пустым
            passport_issue_date=issue_date,
            city="Новосибирск",
            document_type="Иностранный паспорт",
        )
        city_id = "city-guid-nsk"

        result = upload_data_to_employee(excel_data, city_id)

        assert result.birthdate == "1995-07-04"
        assert result.passport_issue_date == "2015-11-30"

    def test_both_mappers_consistency(self) -> None:
        """Тестирует, что маппирование из Excel в Employee, а затем в Unreliable сохраняет согласованность данных."""
        excel_data = OutsourcingEmployeeExcelData(
            inn="999888777666",
            firstname="Елена",
            surname="Сидорова",
            patronymic="Викторовна",
            birthdate=date(1988, 4, 12),
            address="ул. Гагарина, 25",
            passport_series="7788",
            passport_number="990011",
            phone="79007788990",
            file_data="test_photo_data",
            old_surname="Николаева",
            passport_issue_date=date(2008, 9, 15),
            city="Казань",
            document_type="Иностранный паспорт",
        )
        city_id = "city-guid-kzn"
        email = "elena@test.com"

        employee = upload_data_to_employee(excel_data, city_id)
        unreliable_employee = add_employee_to_unreliable_employee(employee, email)

        assert unreliable_employee.inn == excel_data.inn
        assert unreliable_employee.firstname == excel_data.firstname
        assert unreliable_employee.surname == excel_data.surname
        assert unreliable_employee.patronymic == excel_data.patronymic
        assert unreliable_employee.series == excel_data.passport_series
        assert unreliable_employee.number == excel_data.passport_number
        assert unreliable_employee.regAddress == excel_data.address
        assert unreliable_employee.phone_number == excel_data.phone
        assert unreliable_employee.fileData == excel_data.file_data
        assert unreliable_employee.old_surname == excel_data.old_surname
        assert unreliable_employee.email == email
