"""Тесты для контейнеров Banners и Report."""

from core.api.apps.banners.containers import BannersContainer, ReportContainer
from core.api.apps.banners.service_v1 import BannersService, ReportService


class TestBannersContainer:
    """Тесты для внедрения зависимостей BannersContainer."""

    def test_banners_service_creation(self) -> None:
        """Тест создания BannersService через контейнер.

        Проверяет, что контейнер внедрения зависимостей правильно
        создает экземпляр BannersService.
        """
        container = BannersContainer()
        service = container.banners_service()

        assert isinstance(service, BannersService)


class TestReportContainer:
    """Тесты для внедрения зависимостей ReportContainer."""

    def test_report_service_creation(self) -> None:
        """Тест создания ReportService через контейнер.

        Проверяет, что контейнер внедрения зависимостей правильно
        создает все зависимости для ReportService.
        """
        container = ReportContainer()
        service = container.report_service()

        assert isinstance(service, ReportService)
        assert service._client1c is not None
