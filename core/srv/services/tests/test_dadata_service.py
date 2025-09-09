"""Тесты для DaDataService."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from core.srv.services.dadata_service import DaDataService
from core.srv.services.http_client_adapter import HttpClientAdapter


@pytest.fixture
def mock_http_client():
    """Мок HTTP клиент для тестирования."""
    client = MagicMock(spec=HttpClientAdapter)
    client.post = AsyncMock()
    return client


@pytest.fixture
def dadata_service(mock_http_client):
    """Экземпляр DaDataService с замоканными зависимостями."""
    return DaDataService(http_client=mock_http_client, base_url="https://test.dadata.ru")


class TestDaDataService:
    """Тестовые случаи для DaDataService."""

    @pytest.mark.asyncio
    async def test_suggest_party_success(self, dadata_service, mock_http_client):
        """Тест успешного поиска контрагентов."""

        inn = "1234567890"
        mock_response = {
            "status_code": 200,
            "body": {
                "suggestions": [
                    {
                        "data": {
                            "name": {"short_with_opf": "ООО Тест"},
                            "address": {"value": "г. Москва, ул. Тестовая, д. 1"},
                        }
                    }
                ]
            },
        }
        mock_http_client.post.return_value = mock_response

        result = await dadata_service.suggest_party(inn, count=10)

        assert result == mock_response["body"]["suggestions"]
        mock_http_client.post.assert_called_once_with(
            url="https://test.dadata.ru/suggestions/api/4_1/rs/suggest/party", json={"query": inn, "count": 10}
        )

    @pytest.mark.asyncio
    async def test_suggest_party_error_status(self, dadata_service, mock_http_client):
        """Тест поиска контрагентов с статусом ошибки."""

        inn = "1234567890"
        mock_response = {"status_code": 404, "body": {}}
        mock_http_client.post.return_value = mock_response

        result = await dadata_service.suggest_party(inn)

        assert result is None

    @pytest.mark.asyncio
    async def test_find_bank_by_bic_success(self, dadata_service, mock_http_client):
        """Тест успешного поиска банка по БИК."""

        bic = "044525225"
        mock_response = {
            "status_code": 200,
            "body": {"suggestions": [{"name": {"short": "СБЕРБАНК"}, "bic": "044525225"}]},
        }
        mock_http_client.post.return_value = mock_response

        result = await dadata_service.find_bank(bic=bic)

        assert result == mock_response["body"]["suggestions"]
        mock_http_client.post.assert_called_once_with(
            url="https://test.dadata.ru/suggestions/api/4_1/rs/findById/bank", json={"query": bic}
        )

    @pytest.mark.asyncio
    async def test_find_bank_no_params(self, dadata_service, mock_http_client):
        """Тест поиска банка без параметров."""

        result = await dadata_service.find_bank()

        assert result is None
        mock_http_client.post.assert_not_called()


# Command to run this test:
# python -m pytest core/srv/services/tests/test_dadata_service.py -v
