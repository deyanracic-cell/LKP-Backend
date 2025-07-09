"""
Unit tests for OutsourcingServiceImpl.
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
    """Test class for OutsourcingServiceImpl."""

    @pytest.fixture
    def service(self, mock_client_1c, mock_employee_service) -> OutsourcingServiceImpl:
        """Create OutsourcingServiceImpl instance for testing."""
        return OutsourcingServiceImpl(_client1C=mock_client_1c, _employee_service=mock_employee_service)

    @pytest.mark.asyncio
    async def test_get_applications_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_applications_data: list,
    ) -> None:
        """Test successful retrieval of applications."""
        # Arrange
        supplier_id = "11508"
        mock_client_1c.get.return_value = {"data": sample_applications_data}

        # Act
        result = await service.get_applications(supplier_id)

        # Assert
        mock_client_1c.get.assert_called_once()
        assert len(result) == 1
        assert isinstance(result[0], OutsourcingApplicationsData)
        assert result[0].shop.id == "1"
        assert result[0].shop.value == "Test Shop 1"

    @pytest.mark.asyncio
    async def test_get_applications_with_filters(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_applications_data: list,
    ) -> None:
        """Test applications retrieval with filters."""
        # Arrange
        supplier_id = "11508"
        date_from = "2023-12-01"
        date_to = "2023-12-31"
        stores = "1,2,3"
        type_work = "work-type-1"
        direction = "direction-1"

        mock_client_1c.get.return_value = {"data": sample_applications_data}

        # Act
        await service.get_applications(
            supplier_id=supplier_id,
            date_from=date_from,
            date_to=date_to,
            stores=stores,
            type_work=type_work,
            direction=direction,
        )

        # Assert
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
        """Test successful retrieval of day employees."""
        # Arrange
        supplier_id = "11508"
        expected_data = [{"employee": "test-employee"}]
        mock_client_1c.get.return_value = {"data": expected_data}

        # Act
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

        # Assert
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
        """Test successful addition of application row."""
        # Arrange
        supplier_id = "11508"
        mock_employee_service.employee_unreliable_statuses_by_guids.return_value = {
            "employee-guid-1": sample_employee_statuses["employee-guid-1"]
        }
        mock_client_1c.post.return_value = {"success": True}

        # Act
        result = await service.add_application_row(supplier_id, sample_application_add_row_body, test_user)

        # Assert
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
        """Test application row addition with bad employee status."""
        # Arrange
        supplier_id = "11508"
        mock_employee_service.employee_unreliable_statuses_by_guids.return_value = {
            "employee-guid-1": sample_employee_statuses["employee-guid-2"]  # REJECTION status
        }

        # Act & Assert
        with pytest.raises(OutsourcingBadStatusException) as exc_info:
            await service.add_application_row(supplier_id, sample_application_add_row_body, test_user)

        assert "Test Employee 2" in str(exc_info.value)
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
        """Test successful addition of application day."""
        # Arrange
        supplier_id = "11508"
        mock_employee_service.employee_unreliable_statuses_by_guids.return_value = {
            "employee-guid-1": sample_employee_statuses["employee-guid-1"]
        }
        mock_client_1c.post.return_value = {"success": True}

        # Act
        result = await service.add_application_day(supplier_id, sample_application_add_day_body, test_user)

        # Assert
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
        """Test application day addition with empty employee guid."""
        # Arrange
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

        # Act
        result = await service.add_application_day(supplier_id, body, test_user)

        # Assert
        # Should not call employee status check for empty GUIDs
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
        """Test successful retrieval of outsourcing statistics."""
        # Arrange
        supplier_id = "11508"
        mock_client_1c.get.return_value = {"data": sample_statistic_data}

        # Act
        result = await service.get_outsourcing_statistic(supplier_id)

        # Assert
        mock_client_1c.get.assert_called_once()
        assert result == sample_statistic_data

    @pytest.mark.asyncio
    async def test_get_employees_work_type_success(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
        sample_work_types_data: list,
    ) -> None:
        """Test successful retrieval of employees work types."""
        # Arrange
        mock_client_1c.get.return_value = {"data": sample_work_types_data}

        # Act
        result = await service.get_employees_work_type()

        # Assert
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
        """Test successful application completion."""
        # Arrange
        supplier_id = "11508"
        expected_status = True
        mock_client_1c.post.return_value = {"data": [{"status": expected_status}]}

        # Act
        result = await service.add_application_complete(supplier_id, sample_application_complete_body, test_user)

        # Assert
        mock_client_1c.post.assert_called_once()
        assert result == expected_status

    @pytest.mark.asyncio
    async def test_check_employees_status_with_multiple_errors(
        self,
        service: OutsourcingServiceImpl,
        mock_employee_service,
    ) -> None:
        """Test employee status check with multiple problematic employees."""
        # Arrange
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

        # Act & Assert
        with pytest.raises(OutsourcingBadStatusException) as exc_info:
            await service._check_employees_status(supplier_id, employee_guids)

        error_message = str(exc_info.value)
        assert "Employee 1: Неблагонадежный" in error_message
        assert "Employee 2: Отправлено на доработку" in error_message
        assert "Employee 3" not in error_message  # This one should pass

    @pytest.mark.asyncio
    async def test_check_employees_status_all_passed(
        self,
        service: OutsourcingServiceImpl,
        mock_employee_service,
    ) -> None:
        """Test employee status check when all employees pass verification."""
        # Arrange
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

        # Act - should not raise exception
        await service._check_employees_status(supplier_id, employee_guids)

        # Assert - no exception raised
        mock_employee_service.employee_unreliable_statuses_by_guids.assert_called_once_with(supplier_id, employee_guids)

    # FIXME-009: The validate function in utils.py has inconsistent error handling
    # It checks for both status_code attribute and dict structure which could lead to conflicts
    @pytest.mark.asyncio
    async def test_validate_error_handling(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
    ) -> None:
        """Test error handling in validate function."""
        # Arrange - test case for dict with error
        supplier_id = "11508"
        error_response = {"error": True, "messages": ["Test error message"]}
        mock_client_1c.get.return_value = error_response

        # Act & Assert
        with pytest.raises(OutsourcingException) as exc_info:
            await service.get_applications(supplier_id)

        assert "Test error message" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_validate_empty_content_error(
        self,
        service: OutsourcingServiceImpl,
        mock_client_1c,
    ) -> None:
        """Test error handling for empty content."""
        # Arrange
        supplier_id = "11508"
        mock_client_1c.get.return_value = None

        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            await service.get_applications(supplier_id)

        assert "при получении данных произошла ошибка" in str(exc_info.value)
