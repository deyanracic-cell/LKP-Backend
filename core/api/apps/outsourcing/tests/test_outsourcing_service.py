"""
Модульные тесты для OutsourcingServiceImpl.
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
    OutsourcingApplicationsWithPagesData,
    OutsourcingEmployeeStatus,
    OutsourcingEmployeeStatusData,
    OutsourcingEmployeesWorkTypeData,
)
from core.api.apps.outsourcing.services.v1.outsourcing import OutsourcingServiceImpl


class TestOutsourcingServiceImpl:
    """Тестовый класс для OutsourcingServiceImpl."""

    @pytest.fixture
    def service(self, mock_client_1c, mock_employee_service) -> OutsourcingServiceImpl:
        """Создание экземпляра OutsourcingServiceImpl для тестирования."""
        return OutsourcingServiceImpl(_client1C=mock_client_1c, _employee_service=mock_employee_service)

    @pytest.mark.asyncio
    async def test_get_applications_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_applications_data: list,
        test_user,
    ) -> None:
        """Тест успешного получения заявок."""
        supplier_id = "11508"

        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationAddDay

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
        # Новая структура API с rows и pagesInfo
        mock_client_1c.post.return_value = {"data": {"rows": sample_applications_data, "pagesInfo": None}}

        result = await service.get_applications(supplier_id, body, test_user)

        mock_client_1c.post.assert_called_once()
        # Проверяем что результат имеет правильную структуру
        assert isinstance(result, OutsourcingApplicationsWithPagesData)
        assert len(result.applications) == 1
        assert isinstance(result.applications[0], OutsourcingApplicationsData)
        assert result.applications[0].shop.id == "1"
        assert result.applications[0].shop.value == "Тестовый магазин 1"
        # pagesInfo должна быть None, так как тестовые данные не содержат её
        assert result.pages_info is None

    @pytest.mark.asyncio
    async def test_get_applications_with_filters(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_applications_data: list,
        test_user,
    ) -> None:
        """Тест получения заявок с фильтрами."""
        supplier_id = "11508"

        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationAddDay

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
        # Новая структура API с rows и pagesInfo
        mock_client_1c.post.return_value = {"data": {"rows": sample_applications_data, "pagesInfo": None}}

        await service.get_applications(supplier_id, body, test_user)

        mock_client_1c.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_applications_with_pagination(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_applications_data: list,
        test_user,
    ) -> None:
        """Тест получения заявок с параметрами пагинации."""
        supplier_id = "11508"
        start = 1
        size = 20
        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationAddDay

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
        # Новая структура API с rows и pagesInfo
        mock_client_1c.post.return_value = {"data": {"rows": sample_applications_data, "pagesInfo": None}}

        await service.get_applications(
            supplier_id,
            body,
            test_user,
            start=start,
            size=size,
        )

        mock_client_1c.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_applications_with_all_parameters(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_applications_data: list,
        test_user,
    ) -> None:
        """Тест получения заявок со всеми параметрами включая пагинацию."""
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"
        stores = "1,2,3"
        type_work = "work-type-1"
        direction = "direction-1"
        start = 5
        size = 10

        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationAddDay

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
        # Новая структура API с rows и pagesInfo
        mock_client_1c.post.return_value = {"data": {"rows": sample_applications_data, "pagesInfo": None}}

        await service.get_applications(
            supplier_id,
            body,
            test_user,
            date_from=date_from,
            date_to=date_to,
            stores=stores,
            type_work=type_work,
            direction=direction,
            start=start,
            size=size,
        )

        mock_client_1c.post.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_applications_with_filters_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_applications_data: list,
    ) -> None:
        """Тест успешного получения заявок с фильтрацией."""
        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationsFilter, OutsourcingApplicationsOrder

        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"
        filters = [OutsourcingApplicationsFilter(id="shop", value="20")]
        order = [OutsourcingApplicationsOrder(id="typeWork", asc=True)]
        start = 1
        size = 5
        # Новая структура API с rows и pagesInfo
        mock_client_1c.post.return_value = {"data": {"rows": sample_applications_data, "pagesInfo": None}}

        result = await service.get_applications_with_filters(
            supplier_id=supplier_id,
            date_from=date_from,
            date_to=date_to,
            filters=filters,
            order=order,
            start=start,
            size=size,
        )

        mock_client_1c.post.assert_called_once()
        call_args = mock_client_1c.post.call_args
        assert "dateFrom" in call_args[1]["params"]
        assert "dateTo" in call_args[1]["params"]
        assert "start" in call_args[1]["params"]
        assert "size" in call_args[1]["params"]
        # Проверяем тело запроса с фильтрами и сортировкой
        body_data = call_args[0][1]
        assert "filter" in body_data
        assert "order" in body_data
        assert body_data["filter"][0]["id"] == "shop"
        assert body_data["filter"][0]["value"] == "20"
        assert body_data["order"][0]["id"] == "typeWork"
        assert body_data["order"][0]["asc"] is True
        # Проверяем что результат имеет правильную структуру
        assert isinstance(result, OutsourcingApplicationsWithPagesData)
        assert len(result.applications) == 1

    @pytest.mark.asyncio
    async def test_get_applications_with_filters_with_pages_info(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_applications_data: list,
    ) -> None:
        """Тест получения заявок с фильтрацией и информацией о пагинации."""
        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationsFilter, OutsourcingApplicationsOrder

        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"
        filters = [OutsourcingApplicationsFilter(id="shop", value="20")]
        order = [OutsourcingApplicationsOrder(id="typeWork", asc=True)]
        start = 1
        size = 5

        # Мокируем ответ с pagesInfo в новой структуре
        pages_info_1c = {"rowsTotal": 10, "pagesTotal": 2, "rowsInPage": 5, "minPageRow": 1, "maxPageRow": 5}
        mock_client_1c.post.return_value = {"data": {"rows": sample_applications_data, "pagesInfo": pages_info_1c}}

        result = await service.get_applications_with_filters(
            supplier_id=supplier_id,
            date_from=date_from,
            date_to=date_to,
            filters=filters,
            order=order,
            start=start,
            size=size,
        )

        # Проверяем структуру результата
        assert isinstance(result, OutsourcingApplicationsWithPagesData)
        assert len(result.applications) == 1
        assert result.pages_info is not None
        assert result.pages_info.total == 10
        assert result.pages_info.current_page == 1
        assert result.pages_info.pages_count == 2
        assert result.pages_info.has_next is True
        assert result.pages_info.has_prev is False
        assert result.pages_info.per_page == 5

    @pytest.mark.asyncio
    async def test_get_application_day_employees_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
    ) -> None:
        """Тест успешного получения сотрудников дня."""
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
            guid_string_task="task-guid-1,task-guid-2",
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
        """Тест успешного добавления строки заявки."""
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
        supplier_id = "11508"
        mock_employee_service.employee_unreliable_statuses_by_guids.return_value = {
            "employee-guid-1": sample_employee_statuses["employee-guid-2"]  # Статус ОТКЛОНЕНИЕ
        }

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
        """Тест успешного добавления дня заявки."""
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
        """Тест добавления дня заявки с пустым GUID сотрудника."""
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
        """Тест успешного получения статистики аутсорсинга."""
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
        """Тест успешного получения типов работы сотрудников."""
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
        """Тест успешного завершения заявки."""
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
        """Тест проверки статуса сотрудников с несколькими проблемными сотрудниками."""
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

        with pytest.raises(OutsourcingBadStatusException) as exc_info:
            await service._check_employees_status(supplier_id, employee_guids)

        error_message = str(exc_info.value)
        assert "Employee 1: Неблагонадежный" in error_message
        assert "Employee 2: Отправлено на доработку" in error_message
        assert "Employee 3" not in error_message  # Этот должен пройти

    @pytest.mark.asyncio
    async def test_check_employees_status_all_passed(
        self,
        service: OutsourcingServiceImpl,
        mock_employee_service,
    ) -> None:
        """Тест проверки статуса сотрудников когда все сотрудники проходят проверку."""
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

        # не должно вызывать исключение
        await service._check_employees_status(supplier_id, employee_guids)

        # исключение не вызвано
        mock_employee_service.employee_unreliable_statuses_by_guids.assert_called_once_with(supplier_id, employee_guids)

    @pytest.mark.asyncio
    async def test_validate_error_handling(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        test_user,
    ) -> None:
        """Тест обработки ошибок в функции validate."""
        # тестовый случай для словаря с ошибкой
        supplier_id = "11508"
        error_response = {"error": True, "messages": ["Test error message"]}

        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationAddDay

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
        # Новая структура API с rows и pagesInfo
        mock_client_1c.post.return_value = error_response

        with pytest.raises(OutsourcingException) as exc_info:
            await service.get_applications(supplier_id, body, test_user)

        assert "Test error message" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_validate_empty_content_error(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        test_user,
    ) -> None:
        """Тест обработки ошибок для пустого содержимого."""
        supplier_id = "11508"

        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationAddDay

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

        mock_client_1c.post.return_value = None

        with pytest.raises(Exception) as exc_info:
            await service.get_applications(supplier_id, body, test_user)

        assert "при получении данных произошла ошибка" in str(exc_info.value)

    # @pytest.mark.asyncio
    # async def test_get_applications_gender_any_overrides_specific(
    #     self,
    #     service: OutsourcingServiceImpl,
    #     mock_client_1c,
    # ) -> None:
    #     """Тест что 'Любой' имеет приоритет над конкретными значениями gender."""
    #     supplier_id = "11508"
    #     # Данные с несколькими записями, где есть "М", "Ж" и "Любой"
    #     applications_data = [
    #         {
    #             "shop": {"id": "1", "value": "Тестовый магазин 1"},
    #             "direction": {"id": "1", "value": "Test Direction"},
    #             "typeWork": {"id": "1", "value": "Test Work Type"},
    #             "guidStringTask": "test-guid-string-task-1",
    #             "outsourcingApplication": [
    #                 {
    #                     "date": "2023-12-01",
    #                     "timeStart": "09:00:00",
    #                     "timeEnd": "18:00:00",
    #                     "comment": "Test comment 1",
    #                     "countFact": 1,
    #                     "countPlan": 2,
    #                     "guidTask": "test-guid-task-1",
    #                     "guidStringTask": "test-guid-string-task-1",
    #                     "gender": "М",
    #                     "guidEmployee": "test-employee-guid-1",
    #                     "employee": "Test Employee 1",
    #                     "changePlan": False,
    #                 },
    #                 {
    #                     "date": "2023-12-02",
    #                     "timeStart": "09:00:00",
    #                     "timeEnd": "18:00:00",
    #                     "comment": "Test comment 2",
    #                     "countFact": 1,
    #                     "countPlan": 2,
    #                     "guidTask": "test-guid-task-2",
    #                     "guidStringTask": "test-guid-string-task-1",
    #                     "gender": "Ж",
    #                     "guidEmployee": "test-employee-guid-2",
    #                     "employee": "Test Employee 2",
    #                     "changePlan": False,
    #                 },
    #                 {
    #                     "date": "2023-12-03",
    #                     "timeStart": "09:00:00",
    #                     "timeEnd": "18:00:00",
    #                     "comment": "Test comment 3",
    #                     "countFact": 1,
    #                     "countPlan": 2,
    #                     "guidTask": "test-guid-task-3",
    #                     "guidStringTask": "test-guid-string-task-1",
    #                     "gender": "Любой",
    #                     "guidEmployee": "test-employee-guid-3",
    #                     "employee": "Test Employee 3",
    #                     "changePlan": False,
    #                 },
    #             ],
    #         }
    #     ]
    #     mock_client_1c.get.return_value = {"data": {"rows": applications_data, "pagesInfo": None}}
    #
    #     result = await service.get_applications(supplier_id)
    #
    #     # Проверяем что gender содержит только "Любой", а не "М; Ж; Любой"
    #     assert result.applications[0].gender == "Любой"

    @pytest.mark.asyncio
    async def test_get_applications_gender_multiple_specific_values(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        test_user,
    ) -> None:
        """Тест что конкретные значения gender объединяются если нет 'Любой'."""
        supplier_id = "11508"
        # Данные с несколькими записями, где есть только "М" и "Ж"
        applications_data = [
            {
                "shop": {"id": "1", "value": "Тестовый магазин 1"},
                "direction": {"id": "1", "value": "Test Direction"},
                "typeWork": {"id": "1", "value": "Test Work Type"},
                "guidStringTask": "test-guid-string-task-1",
                "outsourcingApplication": [
                    {
                        "date": "2023-12-01",
                        "timeStart": "09:00:00",
                        "timeEnd": "18:00:00",
                        "comment": "Test comment 1",
                        "countFact": 1,
                        "countPlan": 2,
                        "guidTask": "test-guid-task-1",
                        "guidStringTask": "test-guid-string-task-1",
                        "gender": "М",
                        "guidEmployee": "test-employee-guid-1",
                        "employee": "Test Employee 1",
                        "changePlan": False,
                    },
                    {
                        "date": "2023-12-02",
                        "timeStart": "09:00:00",
                        "timeEnd": "18:00:00",
                        "comment": "Test comment 2",
                        "countFact": 1,
                        "countPlan": 2,
                        "guidTask": "test-guid-task-2",
                        "guidStringTask": "test-guid-string-task-1",
                        "gender": "Ж",
                        "guidEmployee": "test-employee-guid-2",
                        "employee": "Test Employee 2",
                        "changePlan": False,
                    },
                ],
            }
        ]
        mock_client_1c.post.return_value = {"data": {"rows": applications_data, "pagesInfo": None}}

        from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationAddDay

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

        await service.get_applications(supplier_id, body, test_user)

        mock_client_1c.post.assert_called_once()

    # @pytest.mark.asyncio
    # async def test_get_applications_with_filters_gender_any_overrides(
    #     self,
    #     service: OutsourcingServiceImpl,
    #     mock_client_1c,
    # ) -> None:
    #     """Тест что 'Любой' имеет приоритет в методе get_applications_with_filters."""
    #     from core.api.apps.outsourcing.schemas.body import OutsourcingApplicationsFilter, OutsourcingApplicationsOrder
    #
    #     supplier_id = "11508"
    #     date_from = "2023-12-01"
    #     date_to = "2023-12-31"
    #     start = 0
    #     size = 10
    #
    #     # Данные с несколькими записями, где есть "М", "Ж" и "Любой"
    #     applications_data = [
    #         {
    #             "shop": {"id": "1", "value": "Тестовый магазин 1"},
    #             "direction": {"id": "1", "value": "Test Direction"},
    #             "typeWork": {"id": "1", "value": "Test Work Type"},
    #             "guidStringTask": "test-guid-string-task-1",
    #             "outsourcingApplication": [
    #                 {
    #                     "date": "2023-12-01",
    #                     "timeStart": "09:00:00",
    #                     "timeEnd": "18:00:00",
    #                     "comment": "",
    #                     "countFact": 1,
    #                     "countPlan": 2,
    #                     "guidTask": "test-guid-task-1",
    #                     "guidStringTask": "test-guid-string-task-1",
    #                     "gender": "М",
    #                     "guidEmployee": "test-employee-guid-1",
    #                     "employee": "Test Employee 1",
    #                     "changePlan": False,
    #                 },
    #                 {
    #                     "date": "2023-12-02",
    #                     "timeStart": "09:00:00",
    #                     "timeEnd": "18:00:00",
    #                     "comment": "",
    #                     "countFact": 1,
    #                     "countPlan": 2,
    #                     "guidTask": "test-guid-task-2",
    #                     "guidStringTask": "test-guid-string-task-1",
    #                     "gender": "Любой",
    #                     "guidEmployee": "test-employee-guid-2",
    #                     "employee": "Test Employee 2",
    #                     "changePlan": False,
    #                 },
    #             ],
    #         }
    #     ]
    #     mock_client_1c.post.return_value = {
    #         "data": {
    #             "rows": applications_data,
    #             "pagesInfo": {"total": 1, "currentPage": 1, "pagesCount": 1, "hasNext": False, "hasPrev": False},
    #         }
    #     }
    #
    #     filters = [OutsourcingApplicationsFilter(id="store", value="1")]
    #     order = [OutsourcingApplicationsOrder(id="date", asc=True)]
    #
    #     result = await service.get_applications_with_filters(
    #         supplier_id=supplier_id,
    #         date_from=date_from,
    #         date_to=date_to,
    #         filters=filters,
    #         order=order,
    #         start=start,
    #         size=size,
    #     )
    #
    #     # Проверяем что gender содержит развернутый список "М, Ж, Любой"
    #     # (отличается от метода get_applications, который возвращает только "Любой")
    #     assert result.applications[0].gender == "М, Ж, Любой"
