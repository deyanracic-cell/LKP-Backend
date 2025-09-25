"""
Модульные тесты для модуля контейнеров аутсорсинга.
"""

from unittest.mock import Mock

import pytest

from core.api.apps.outsourcing.containers import OutsourcingContainer
from core.api.apps.outsourcing.services.v1.employee import OutsourcingEmployeeServiceImpl
from core.api.apps.outsourcing.services.v1.outsourcing import OutsourcingServiceImpl
from core.api.apps.outsourcing.services.v1.pretension import OutsourcingPretensionServiceImpl
from core.api.apps.outsourcing.services.v1.reports.plan_fact_divergence import PlanFactDivergenceReportServiceImpl
from core.api.apps.outsourcing.services.v1.reports.quality_of_work import QualityOfWorkReportServiceImpl
from core.api.apps.outsourcing.services.v1.reports.sheet_completed import SheetCompletedReportServiceImpl
from core.api.apps.outsourcing.services.v1.unreliable import OutsourcingUnreliableServiceImpl


class TestOutsourcingContainer:
    """Тестовый класс для настройки внедрения зависимостей OutsourcingContainer."""

    @pytest.fixture
    def container(self) -> OutsourcingContainer:
        """Создает экземпляр OutsourcingContainer для тестирования."""
        return OutsourcingContainer()

    def test_container_creation(self, container: OutsourcingContainer) -> None:
        """Тестирует успешное создание контейнера."""
        assert container is not None

    def test_container_wiring_configuration(self, container: OutsourcingContainer) -> None:
        """Тестирует правильную конфигурацию подключения контейнера."""
        assert hasattr(container, "wiring_config")
        assert container.wiring_config.packages == [".routers"]

    def test_unreliable_service_provider(self, container: OutsourcingContainer) -> None:
        """Тестирует конфигурацию провайдера сервиса НБС."""
        service = container.unreliable_service()

        assert service is not None
        assert isinstance(service, OutsourcingUnreliableServiceImpl)

    def test_employee_service_provider(self, container: OutsourcingContainer) -> None:
        """Тестирует конфигурацию провайдера сервиса сотрудников."""
        service = container.employee_service()

        assert service is not None
        assert isinstance(service, OutsourcingEmployeeServiceImpl)

    def test_outsourcing_service_provider(self, container: OutsourcingContainer) -> None:
        """Тестирует конфигурацию провайдера сервиса аутсорсинга."""
        service = container.outsourcing_service()

        assert service is not None
        assert isinstance(service, OutsourcingServiceImpl)

    def test_pretension_service_provider(self, container: OutsourcingContainer) -> None:
        """Тестирует конфигурацию провайдера сервиса претензий."""
        service = container.pretension_service()

        assert service is not None
        assert isinstance(service, OutsourcingPretensionServiceImpl)

    def test_sheet_completed_report_provider(self, container: OutsourcingContainer) -> None:
        """Тестирует конфигурацию провайдера сервиса отчета выполненных листов."""
        service = container.sheet_completed_report()

        assert service is not None
        assert isinstance(service, SheetCompletedReportServiceImpl)

    def test_plan_fact_divergence_report_provider(self, container: OutsourcingContainer) -> None:
        """Тестирует конфигурацию провайдера сервиса отчета отклонений план-факт."""
        service = container.plan_fact_divergence_report()

        assert service is not None
        assert isinstance(service, PlanFactDivergenceReportServiceImpl)

    def test_quality_of_work_report_provider(self, container: OutsourcingContainer) -> None:
        """Тестирует конфигурацию провайдера сервиса отчета качества работы."""
        service = container.quality_of_work_report()

        assert service is not None
        assert isinstance(service, QualityOfWorkReportServiceImpl)

    def test_provider_dependencies_injection(self, container: OutsourcingContainer) -> None:
        """Тестирует правильное внедрение зависимостей провайдерами."""
        employee_service = container.employee_service()
        outsourcing_service = container.outsourcing_service()

        assert hasattr(employee_service, "_client1C")
        assert hasattr(employee_service, "_unreliable_service")
        assert hasattr(employee_service, "_client_excel")
        assert hasattr(employee_service, "_comm_service")

        assert hasattr(outsourcing_service, "_client1C")
        assert hasattr(outsourcing_service, "_employee_service")

    def test_container_override_capability(self, container: OutsourcingContainer) -> None:
        """Тестирует возможность переопределения провайдеров контейнера для тестирования."""
        mock_service = Mock()

        container.employee_service.override(mock_service)
        overridden_service = container.employee_service()

        assert overridden_service is mock_service

        container.employee_service.reset_override()

    def test_singleton_behavior(self, container: OutsourcingContainer) -> None:
        """Тестирует создание сервисов как синглтонов."""
        service1 = container.employee_service()
        service2 = container.employee_service()

        assert service1 is service2

    def test_all_services_can_be_created(self, container: OutsourcingContainer) -> None:
        """Тестирует успешное создание всех сервисов без ошибок."""
        assert container.unreliable_service() is not None
        assert container.employee_service() is not None
        assert container.outsourcing_service() is not None
        assert container.pretension_service() is not None
        assert container.sheet_completed_report() is not None
        assert container.plan_fact_divergence_report() is not None
        assert container.quality_of_work_report() is not None

    def test_container_reset(self, container: OutsourcingContainer) -> None:
        """Тестирует функциональность сброса контейнера."""
        service_before = container.employee_service()

        container.reset_singletons()
        service_after = container.employee_service()

        assert service_before is not service_after

    def test_container_with_manual_dependency_override(self, container: OutsourcingContainer) -> None:
        """Тестирует поведение контейнера с вручную переопределенными зависимостями."""
        mock_client = Mock()

        container._client_unreliable.override(mock_client)
        unreliable_service = container.unreliable_service()

        assert unreliable_service._client_unreliable is mock_client
        container._client_unreliable.reset_override()

    def test_container_configuration_completeness(self, container: OutsourcingContainer) -> None:
        """Тестирует полноту конфигурации всех необходимых провайдеров в контейнере."""
        expected_providers = [
            "unreliable_service",
            "employee_service",
            "outsourcing_service",
            "pretension_service",
            "outsourcing_service_test",
            "sheet_completed_report",
            "plan_fact_divergence_report",
            "quality_of_work_report",
        ]

        for provider_name in expected_providers:
            assert hasattr(container, provider_name), f"Отсутствует провайдер: {provider_name}"
            provider = getattr(container, provider_name)
            assert callable(provider), f"Провайдер {provider_name} не вызываемый"
