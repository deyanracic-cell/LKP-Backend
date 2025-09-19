<<<<<<< HEAD
"""
Unit-тесты для OutsourcingServiceImpl.
=======
"""Модульные тесты для OutsourcingServiceImpl.
>>>>>>> develop
"""

import pytest

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.exceptions import OutsourcingBadStatusException, OutsourcingException
from core.api.apps.outsourcing.schemas.body import (
    OutsourcingApplicationAddDayBody,
    OutsourcingApplicationAddRowBody,
    OutsourcingApplicationCompleteBody,
)
from core.api.apps.outsourcing.schemas.data import (
    OutsourcingApplicationsData,
    OutsourcingEmployeeStatus,
    OutsourcingEmployeeStatusData,
    OutsourcingEmployeesWorkTypeData,
)
from core.api.apps.outsourcing.services.v1.outsourcing import OutsourcingServiceImpl


class TestOutsourcingServiceImpl:
    """Тестовый класс для OutsourcingServiceImpl."""

    @pytest.fixture
    def service(self, mock_client_1c, mock_employee_service) -> OutsourcingServiceImpl:
<<<<<<< HEAD
        """Создание экземпляра OutsourcingServiceImpl для тестирования."""
=======
        """Создать экземпляр OutsourcingServiceImpl для тестирования."""
>>>>>>> develop
        return OutsourcingServiceImpl(_client1C=mock_client_1c, _employee_service=mock_employee_service)

    @pytest.mark.asyncio
    async def test_get_applications_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_applications_data: list,
    ) -> None:
<<<<<<< HEAD
        """Тест на успешное получение заявок."""

=======
        """Тест успешного получения заявок."""
>>>>>>> develop
        supplier_id = "11508"
        mock_client_1c.get.return_value = {"data": sample_applications_data}

        result = await service.get_applications(supplier_id)

        mock_client_1c.get.assert_called_once()
        assert len(result) == 1
        assert isinstance(result[0], OutsourcingApplicationsData)
        assert result[0].shop.id == "1"
        assert result[0].shop.value == "Тестовый магазин 1"

    @pytest.mark.asyncio
    async def test_get_applications_with_filters(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_applications_data: list,
    ) -> None:
<<<<<<< HEAD
        """Тест на успешное получение заявок с фильтрами."""

=======
        """Тест получения заявок с фильтрами."""
>>>>>>> develop
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"
        stores = "1,2,3"
        type_work = "work-type-1"
        direction = "direction-1"

        mock_client_1c.get.return_value = {"data": sample_applications_data}

        await service.get_applications(
            supplier_id=supplier_id,
            date_from=date_from,
            date_to=date_to,
            stores=stores,
            type_work=type_work,
            direction=direction,
        )

        mock_client_1c.get.assert_called_once()
        call_args = mock_client_1c.get.call_args
        assert "dateFrom" in call_args[1]["params"]
        assert "dateTo" in call_args[1]["params"]
        assert "stores" in call_args[1]["params"]
        assert "typeWork" in call_args[1]["params"]
        assert "direction" in call_args[1]["params"]

    @pytest.mark.asyncio
    async def test_get_application_day_employees_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
    ) -> None:
<<<<<<< HEAD
        """Тест на успешное получение сотрудников на день."""

=======
        """Тест успешного получения сотрудников на день."""
>>>>>>> develop
        supplier_id = "11508"
        expected_data = [{"employee": "test-employee"}]
        mock_client_1c.get.return_value = {"data": expected_data}

        result = await service.get_application_day_employees(
            supplier_id=supplier_id,
            date_start="2023-12-01",
            date_end="2023-12-01",
            gender="ANY",
            store="store-1",
            type_work="work-type-1",
            direction="direction-1",
            guid_task="task-guid",
        )

        mock_client_1c.get.assert_called_once()
        assert result == expected_data

    @pytest.mark.asyncio
    async def test_add_application_row_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        mock_employee_service,
        sample_application_add_row_body: OutsourcingApplicationAddRowBody,
        test_user: User,
        sample_employee_statuses: dict,
    ) -> None:
<<<<<<< HEAD
        """Тест на успешное добавление строки заявки."""

=======
        """Тест успешного добавления строки заявки."""
>>>>>>> develop
        supplier_id = "11508"
        mock_employee_service.employee_unreliable_statuses_by_guids.return_value = {
            "employee-guid-1": sample_employee_statuses["employee-guid-1"]
        }
        mock_client_1c.post.return_value = {"success": True}

        result = await service.add_application_row(supplier_id, sample_application_add_row_body, test_user)

        mock_employee_service.employee_unreliable_statuses_by_guids.assert_called_once()
        mock_client_1c.post.assert_called_once()
        assert result is True

    @pytest.mark.asyncio
    async def test_add_application_row_bad_employee_status(
        self,
        service: OutsourcingServiceImpl,
        mock_employee_service,
        sample_application_add_row_body: OutsourcingApplicationAddRowBody,
        test_user: User,
        sample_employee_statuses: dict,
    ) -> None:
        """Тест добавления строки заявки с плохим статусом сотрудника."""
<<<<<<< HEAD

=======
>>>>>>> develop
        supplier_id = "11508"
        mock_employee_service.employee_unreliable_statuses_by_guids.return_value = {
            "employee-guid-1": sample_employee_statuses["employee-guid-2"]  # статус REJECTION
        }

<<<<<<< HEAD
=======
        # Выполнение и проверка
>>>>>>> develop
        with pytest.raises(OutsourcingBadStatusException) as exc_info:
            await service.add_application_row(supplier_id, sample_application_add_row_body, test_user)

        assert "Тестовый сотрудник 2" in str(exc_info.value)
        assert "Неблагонадежный" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_add_application_day_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        mock_employee_service,
        sample_application_add_day_body: OutsourcingApplicationAddDayBody,
        test_user: User,
        sample_employee_statuses: dict,
    ) -> None:
<<<<<<< HEAD
        """Тест на успешное добавление дня заявки."""

=======
        """Тест успешного добавления дня заявки."""
>>>>>>> develop
        supplier_id = "11508"
        mock_employee_service.employee_unreliable_statuses_by_guids.return_value = {
            "employee-guid-1": sample_employee_statuses["employee-guid-1"]
        }
        mock_client_1c.post.return_value = {"success": True}

        result = await service.add_application_day(supplier_id, sample_application_add_day_body, test_user)

        mock_employee_service.employee_unreliable_statuses_by_guids.assert_called_once()
        mock_client_1c.post.assert_called_once()
        assert result is True

    @pytest.mark.asyncio
    async def test_add_application_day_with_empty_guid(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        mock_employee_service,
        test_user: User,
    ) -> None:
<<<<<<< HEAD
        """Тест на успешное добавление дня заявки с пустым GUID сотрудника."""

=======
        """Тест добавления дня заявки с пустым GUID сотрудника."""
>>>>>>> develop
        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationAddDay

        supplier_id = "11508"
        body = OutsourcingApplicationAddDayBody(
            typeWork="work-type-1",
            direction="direction-1",
            store="store-1",
            date="2023-12-01",
            guidStringTask="guid-string-task-1",
            employees=[
                OutsourcingApplicationAddDay(
                    employeeGuid="00000000-0000-0000-0000-000000000000",
                    timeStart="09:00:00",
                    timeEnd="18:00:00",
                    guidStringTask="guid-string-task-1",
                )
            ],
        )

        mock_client_1c.post.return_value = {"success": True}

        result = await service.add_application_day(supplier_id, body, test_user)

        # Не должен вызывать проверку статуса сотрудника для пустых GUID
        mock_employee_service.employee_unreliable_statuses_by_guids.assert_not_called()
        mock_client_1c.post.assert_called_once()
        assert result is True

    @pytest.mark.asyncio
    async def test_get_outsourcing_statistic_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_statistic_data: dict,
    ) -> None:
<<<<<<< HEAD
        """Тест на успешное получение статистики сервиса."""

=======
        """Тест успешного получения статистики аутсорсинга."""
>>>>>>> develop
        supplier_id = "11508"
        mock_client_1c.get.return_value = {"data": sample_statistic_data}

        result = await service.get_outsourcing_statistic(supplier_id)

        mock_client_1c.get.assert_called_once()
        assert result == sample_statistic_data

    @pytest.mark.asyncio
    async def test_get_employees_work_type_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_work_types_data: list,
    ) -> None:
<<<<<<< HEAD
        """Тест на успешное получение типов работ сотрудников."""

=======
        """Тест успешного получения типов работ сотрудников."""
>>>>>>> develop
        mock_client_1c.get.return_value = {"data": sample_work_types_data}

        result = await service.get_employees_work_type()

        mock_client_1c.get.assert_called_once()
        assert len(result) == 2
        assert all(isinstance(item, OutsourcingEmployeesWorkTypeData) for item in result)

    @pytest.mark.asyncio
    async def test_add_application_complete_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_application_complete_body: OutsourcingApplicationCompleteBody,
        test_user: User,
    ) -> None:
<<<<<<< HEAD
        """Тест на успешное завершение заявки."""

=======
        """Тест успешного завершения заявки."""
>>>>>>> develop
        supplier_id = "11508"
        expected_status = True
        mock_client_1c.post.return_value = {"data": [{"status": expected_status}]}

        result = await service.add_application_complete(supplier_id, sample_application_complete_body, test_user)

        mock_client_1c.post.assert_called_once()
        assert result == expected_status

    @pytest.mark.asyncio
    async def test_check_employees_status_with_multiple_errors(
        self,
        service: OutsourcingServiceImpl,
        mock_employee_service,
    ) -> None:
<<<<<<< HEAD
        """Тест на проверку статуса сотрудников с несколькими проблемами."""

=======
        """Тест проверки статуса сотрудников с несколькими проблемными сотрудниками."""
>>>>>>> develop
        supplier_id = "11508"
        employee_guids = ["guid-1", "guid-2", "guid-3"]

        statuses = {
            "guid-1": OutsourcingEmployeeStatusData(
                id="1",
                guid_unreliable="unreliable-1",
                employee="Employee 1",
                status=OutsourcingEmployeeStatus.REJECTION,
                rejection_reason="Security concerns",
                reason_for_revision=None,
            ),
            "guid-2": OutsourcingEmployeeStatusData(
                id="2",
                guid_unreliable="unreliable-2",
                employee="Employee 2",
                status=OutsourcingEmployeeStatus.REVISION,
                rejection_reason=None,
                reason_for_revision="Documents needed",
            ),
            "guid-3": OutsourcingEmployeeStatusData(
                id="3",
                guid_unreliable="unreliable-3",
                employee="Employee 3",
                status=OutsourcingEmployeeStatus.VERIFICATION_PASSED,
                rejection_reason=None,
                reason_for_revision=None,
            ),
        }

        mock_employee_service.employee_unreliable_statuses_by_guids.return_value = statuses

<<<<<<< HEAD
=======
        # Выполнение и проверка
>>>>>>> develop
        with pytest.raises(OutsourcingBadStatusException) as exc_info:
            await service._check_employees_status(supplier_id, employee_guids)

        error_message = str(exc_info.value)
        assert "Employee 1: Неблагонадежный" in error_message
        assert "Employee 2: Отправлено на доработку" in error_message
<<<<<<< HEAD
        assert "Employee 3" not in error_message  # этот должен пройти проверку
=======
        assert "Employee 3" not in error_message  # Этот должен пройти
>>>>>>> develop

    @pytest.mark.asyncio
    async def test_check_employees_status_all_passed(
        self,
        service: OutsourcingServiceImpl,
        mock_employee_service,
    ) -> None:
<<<<<<< HEAD
        """Тест на проверку статуса сотрудников когда все сотрудники прошли верификацию."""

=======
        """Тест проверки статуса сотрудников, когда все сотрудники проходят проверку."""
>>>>>>> develop
        supplier_id = "11508"
        employee_guids = ["guid-1", "guid-2"]

        statuses = {
            "guid-1": OutsourcingEmployeeStatusData(
                id="1",
                guid_unreliable="unreliable-1",
                employee="Employee 1",
                status=OutsourcingEmployeeStatus.VERIFICATION_PASSED,
                rejection_reason=None,
                reason_for_revision=None,
            ),
            "guid-2": OutsourcingEmployeeStatusData(
                id="2",
                guid_unreliable="unreliable-2",
                employee="Employee 2",
                status=OutsourcingEmployeeStatus.VERIFICATION_PASSED,
                rejection_reason=None,
                reason_for_revision=None,
            ),
        }

        mock_employee_service.employee_unreliable_statuses_by_guids.return_value = statuses

<<<<<<< HEAD
        await service._check_employees_status(supplier_id, employee_guids)
        mock_employee_service.employee_unreliable_statuses_by_guids.assert_called_once_with(supplier_id, employee_guids)

    # FIXME-009: Функция validate в utils.py имеет несогласованную обработку ошибок
=======
        # Выполнение - не должно выбрасывать исключение
        await service._check_employees_status(supplier_id, employee_guids)

        # Проверка - исключение не выброшено
        mock_employee_service.employee_unreliable_statuses_by_guids.assert_called_once_with(supplier_id, employee_guids)

    # FIXME-009: Функция validate в utils.py имеет непоследовательную обработку ошибок
>>>>>>> develop
    # Она проверяет как атрибут status_code, так и структуру словаря, что может привести к конфликтам
    @pytest.mark.asyncio
    async def test_validate_error_handling(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
    ) -> None:
<<<<<<< HEAD
        """Тест на обработку ошибок в функции validate."""
        # test case for dict with error
=======
        """Тест обработки ошибок в функции validate."""
        # тестовый случай для словаря с ошибкой
>>>>>>> develop
        supplier_id = "11508"
        error_response = {"error": True, "messages": ["Test error message"]}
        mock_client_1c.get.return_value = error_response

        with pytest.raises(OutsourcingException) as exc_info:
            await service.get_applications(supplier_id)

        assert "Test error message" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_validate_empty_content_error(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
    ) -> None:
<<<<<<< HEAD
        """Тест на обработку ошибок для пустого контента."""

=======
        """Тест обработки ошибок для пустого содержимого."""
>>>>>>> develop
        supplier_id = "11508"
        mock_client_1c.get.return_value = None

        with pytest.raises(Exception) as exc_info:
            await service.get_applications(supplier_id)

        assert "при получении данных произошла ошибка" in str(exc_info.value)
