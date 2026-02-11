"""Тесты для DaDataService с использованием библиотеки dadata."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from core.srv.services.dadata_service import DaDataService


@pytest.fixture
def dadata_service():
    """Экземпляр DaDataService для тестирования."""
    with patch("core.srv.services.dadata_service.Dadata") as mock_dadata_class:
        mock_dadata_instance = MagicMock()
        mock_dadata_class.return_value = mock_dadata_instance
        service = DaDataService()
        service._dadata = mock_dadata_instance

        mock_engine = MagicMock()
        mock_engine.find_one = AsyncMock(return_value=None)

        with patch("core.srv.services.dadata_service.engine", mock_engine):
            yield service


class TestDaDataService:
    """Тестовые случаи для DaDataService."""

    @pytest.mark.asyncio
    async def test_suggest_party_success(self, dadata_service):
        """Тест успешного поиска контрагентов через библиотеку dadata."""

        inn = "1234567890"
        expected_result = [
            {
                "data": {
                    "name": {"short_with_opf": "ООО Тест"},
                    "address": {"value": "г. Москва, ул. Тестовая, д. 1"},
                }
            }
        ]

        dadata_service._dadata.suggest.return_value = expected_result

        result = await dadata_service.suggest_party(inn, count=10)

        assert result == expected_result
        dadata_service._dadata.suggest.assert_called_once_with("party", inn, 10)

    @pytest.mark.asyncio
    async def test_suggest_party_exception(self, dadata_service):
        """Тест обработки исключения при поиске контрагентов."""

        inn = "1234567890"

        dadata_service._dadata.suggest.side_effect = Exception("API Error")

        result = await dadata_service.suggest_party(inn)

        assert result is None

    @pytest.mark.asyncio
    async def test_find_bank_by_bic_success(self, dadata_service):
        """Тест успешного поиска банка по БИК через библиотеку dadata."""

        bic = "044525225"
        expected_result = [{"name": {"short": "СБЕРБАНК"}, "bic": "044525225"}]

        dadata_service._dadata.find_by_id.return_value = expected_result

        result = await dadata_service.find_bank(bic=bic)

        assert result == expected_result
        dadata_service._dadata.find_by_id.assert_called_once_with("bank", bic)

    @pytest.mark.asyncio
    async def test_find_bank_by_inn_success(self, dadata_service):
        """Тест успешного поиска банка по ИНН через библиотеку dadata."""

        inn = "7707083893"
        expected_result = [{"name": {"short": "СБЕРБАНК"}, "inn": "7707083893"}]

        dadata_service._dadata.find_by_id.return_value = expected_result

        result = await dadata_service.find_bank(inn=inn)

        assert result == expected_result
        dadata_service._dadata.find_by_id.assert_called_once_with("bank", inn)

    @pytest.mark.asyncio
    async def test_find_bank_no_params(self, dadata_service):
        """Тест поиска банка без параметров."""

        result = await dadata_service.find_bank()

        assert result is None

    @pytest.mark.asyncio
    async def test_find_bank_exception(self, dadata_service):
        """Тест обработки исключения при поиске банка."""

        bic = "044525225"

        dadata_service._dadata.find_by_id.side_effect = Exception("Network Error")

        result = await dadata_service.find_bank(bic=bic)

        assert result is None


# Command to run this test:
# python -m pytest core/srv/services/tests/test_dadata_service.py -v
