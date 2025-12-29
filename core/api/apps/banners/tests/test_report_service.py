"""Тесты для ReportService."""

from typing import Dict

import pytest

from core.api.apps.banners.exceptions import ReportException
from core.api.apps.banners.service_v1 import ReportService


class TestReportServiceGetTradeTurnoverReport:
    """Тесты для метода get_trade_turnover_report."""

    async def test_get_trade_turnover_report_success(
        self, report_service: ReportService, mock_client1c_protocol
    ) -> None:
        """Тест успешного получения отчета о товарообороте.

        Args:
            report_service: фикстура ReportService с мок-зависимостями
            mock_client1c_protocol: мок Client1cProtocol
        """
        supplier_id = "supplier1"
        date_start = "2024-01-01"
        date_end = "2024-01-31"

        result = await report_service.get_trade_turnover_report(supplier_id, date_start, date_end)

        assert isinstance(result, Dict)
        assert "total_turnover" in result
        assert result["total_turnover"] == 1000000

        # Проверка, что вызван правильный endpoint
        mock_client1c_protocol.get_endpoint.assert_called_once_with(
            f"undersupply/reports/trade/turnover/{supplier_id}/{date_start}/{date_end}"
        )

    async def test_get_trade_turnover_report_missing_supplier_id(
        self, report_service: ReportService
    ) -> None:
        """Тест ошибки при отсутствии supplier_id.

        Args:
            report_service: фикстура ReportService с мок-зависимостями
        """
        with pytest.raises(ReportException, match="Отсутствуют обязательные параметры"):
            await report_service.get_trade_turnover_report("", "2024-01-01", "2024-01-31")

    async def test_get_trade_turnover_report_missing_date_start(
        self, report_service: ReportService
    ) -> None:
        """Тест ошибки при отсутствии date_start.

        Args:
            report_service: фикстура ReportService с мок-зависимостями
        """
        with pytest.raises(ReportException, match="Отсутствуют обязательные параметры"):
            await report_service.get_trade_turnover_report("supplier1", "", "2024-01-31")

    async def test_get_trade_turnover_report_missing_date_end(
        self, report_service: ReportService
    ) -> None:
        """Тест ошибки при отсутствии date_end.

        Args:
            report_service: фикстура ReportService с мок-зависимостями
        """
        with pytest.raises(ReportException, match="Отсутствуют обязательные параметры"):
            await report_service.get_trade_turnover_report("supplier1", "2024-01-01", "")

    async def test_get_trade_turnover_report_1c_error(
        self, report_service: ReportService, mock_client1c_protocol
    ) -> None:
        """Тест обработки ошибки при возврате ошибки от 1C.

        Args:
            report_service: фикстура ReportService с мок-зависимостями
            mock_client1c_protocol: мок Client1cProtocol
        """
        mock_client1c_protocol.get_endpoint.return_value = {
            "error": 1,
            "messages": ["Ошибка на стороне 1C"],
        }

        with pytest.raises(ReportException):
            await report_service.get_trade_turnover_report("supplier1", "2024-01-01", "2024-01-31")

    async def test_get_trade_turnover_report_empty_response(
        self, report_service: ReportService, mock_client1c_protocol
    ) -> None:
        """Тест обработки ошибки при пустом ответе от 1C.

        Args:
            report_service: фикстура ReportService с мок-зависимостями
            mock_client1c_protocol: мок Client1cProtocol
        """
        mock_client1c_protocol.get_endpoint.return_value = None

        with pytest.raises(ReportException, match="При получении данных произошла ошибка"):
            await report_service.get_trade_turnover_report("supplier1", "2024-01-01", "2024-01-31")

    async def test_get_trade_turnover_report_complex_data(
        self, report_service: ReportService, mock_client1c_protocol
    ) -> None:
        """Тест обработки сложной структуры данных отчета.

        Args:
            report_service: фикстура ReportService с мок-зависимостями
            mock_client1c_protocol: мок Client1cProtocol
        """
        complex_data = {
            "error": 0,
            "data": {
                "total_turnover": 5000000,
                "period": {"start": "2024-01-01", "end": "2024-12-31"},
                "items": [
                    {"product": "Product A", "quantity": 500, "amount": 2500000},
                    {"product": "Product B", "quantity": 300, "amount": 1500000},
                    {"product": "Product C", "quantity": 200, "amount": 1000000},
                ],
                "statistics": {
                    "average_order_value": 50000,
                    "total_orders": 100,
                },
            },
        }
        mock_client1c_protocol.get_endpoint.return_value = complex_data

        result = await report_service.get_trade_turnover_report(
            "supplier1", "2024-01-01", "2024-12-31"
        )

        assert result["total_turnover"] == 5000000
        assert len(result["items"]) == 3
        assert "statistics" in result
        assert result["statistics"]["total_orders"] == 100
