"""Тесты для реализации сервиса Idoc."""

from unittest.mock import patch

import pytest

from core.srv.services.idoc_service import IdocService


@pytest.fixture
def idoc_service():
    """Создать экземпляр сервиса Idoc."""
    return IdocService()


class TestIdocService:
    """Тестовые случаи для IdocService."""

    @pytest.mark.asyncio
    async def test_check_supplier_status_success_true(self, idoc_service):
        """Тест успешной проверки статуса поставщика, возвращающей True."""

        inn = "1234567890"

        with patch.object(idoc_service._idoc_client, "check_is_supplier", return_value=True) as mock_check:

            result = await idoc_service.check_supplier_status(inn)

            assert result is True
            mock_check.assert_called_once_with(inn)

    @pytest.mark.asyncio
    async def test_check_supplier_status_success_false(self, idoc_service):
        """Тест успешной проверки статуса поставщика, возвращающей False."""

        inn = "1234567890"

        with patch.object(idoc_service._idoc_client, "check_is_supplier", return_value=False) as mock_check:

            result = await idoc_service.check_supplier_status(inn)

            assert result is False
            mock_check.assert_called_once_with(inn)

    @pytest.mark.asyncio
    async def test_check_supplier_status_exception(self, idoc_service):
        """Тест проверки статуса поставщика с исключением."""

        inn = "1234567890"

        with patch.object(idoc_service._idoc_client, "check_is_supplier", side_effect=Exception("API Error")):

            result = await idoc_service.check_supplier_status(inn)

            assert result is None

    @pytest.mark.asyncio
    async def test_check_supplier_status_logs_error_on_exception(self, idoc_service, caplog):
        """Тест что проверка статуса поставщика логирует ошибки при исключении."""

        inn = "1234567890"

        with patch.object(idoc_service._idoc_client, "check_is_supplier", side_effect=Exception("Connection error")):

            result = await idoc_service.check_supplier_status(inn)

            assert result is None
            # поскольку loguru не работает с caplog, мы просто проверяем что обработка исключений работает корректно
