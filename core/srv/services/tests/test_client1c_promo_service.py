"""Unit tests for Client1cPromoService."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from core.srv.func.http_client import AbstractAsyncHTTP
from core.srv.messages_log import AbstractLogger
from core.srv.services.client1c_lkp_api.promo import Client1cPromoService
from core.srv.services.client_1c.services.client_1c import MethodResult


@pytest.fixture
def mock_api_client() -> AbstractAsyncHTTP:
    """Create mock API client."""
    mock = MagicMock(spec=AbstractAsyncHTTP)
    mock.get = AsyncMock()
    mock.post = AsyncMock()
    mock.put = AsyncMock()
    mock.delete = AsyncMock()
    mock.patch = AsyncMock()
    return mock


@pytest.fixture
def mock_logger() -> AbstractLogger:
    """Create mock logger."""
    mock = MagicMock(spec=AbstractLogger)
    mock.info = MagicMock()
    mock.error = MagicMock()
    return mock


@pytest.fixture
def promo_service(mock_api_client: AbstractAsyncHTTP, mock_logger: AbstractLogger) -> Client1cPromoService:
    """Create Client1cPromoService instance."""
    return Client1cPromoService(
        authorization="Basic test_auth",
        api_client=mock_api_client,
        logger_instance=mock_logger,
        base_url="https://test.example.com/api",
    )


class TestClient1cPromoService:
    """Test Client1cPromoService methods."""

    @pytest.mark.asyncio
    async def test_get_cells_available_success(
        self, promo_service: Client1cPromoService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_cells_available returns available cells data."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": {"cells": [{"id": "cell1", "available": True}]}},
        }

        result = await promo_service.get_cells_available("sup123", "2024-12-31", {"filter": "active"})

        mock_api_client.get.assert_called_once()
        assert result == {"data": {"cells": [{"id": "cell1", "available": True}]}}

    @pytest.mark.asyncio
    async def test_get_proposal_status_success(
        self, promo_service: Client1cPromoService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_proposal_status returns proposal status."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": {"status": "approved", "proposal_id": "prop1"}},
        }

        result = await promo_service.get_proposal_status("prop1", None)

        mock_api_client.get.assert_called_once()
        assert result == {"data": {"status": "approved", "proposal_id": "prop1"}}

    @pytest.mark.asyncio
    async def test_get_agreement_success(
        self, promo_service: Client1cPromoService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test get_agreement returns agreement document."""
        mock_api_client.get.return_value = {
            "status_code": 200,
            "body": {"data": {"document_url": "https://example.com/agreement.pdf"}},
        }

        result = await promo_service.get_agreement("prop1", {"lang": "ru"})

        mock_api_client.get.assert_called_once()
        assert result == {"data": {"document_url": "https://example.com/agreement.pdf"}}

    @pytest.mark.asyncio
    async def test_send_for_approval_success(
        self, promo_service: Client1cPromoService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test send_for_approval sends proposal for approval."""
        mock_api_client.post.return_value = {
            "status_code": 200,
            "body": {"data": {"status": "sent_for_approval", "proposal_id": "prop1"}},
        }

        data = {"proposal_id": "prop1", "comment": "Please review"}
        result = await promo_service.send_for_approval("user123", data)

        mock_api_client.post.assert_called_once()
        assert result == {"data": {"status": "sent_for_approval", "proposal_id": "prop1"}}

    @pytest.mark.asyncio
    async def test_create_proposal_success(
        self, promo_service: Client1cPromoService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test create_proposal creates new promo proposal."""
        mock_api_client.post.return_value = {
            "status_code": 200,
            "body": {"data": {"id": "prop_new", "status": "draft"}},
        }

        data = {"title": "New Promo", "cells": ["cell1", "cell2"]}
        result = await promo_service.create_proposal("user123", data)

        mock_api_client.post.assert_called_once()
        assert result == {"data": {"id": "prop_new", "status": "draft"}}

    @pytest.mark.asyncio
    async def test_edit_proposal_success(
        self, promo_service: Client1cPromoService, mock_api_client: AbstractAsyncHTTP
    ) -> None:
        """Test edit_proposal updates existing proposal."""
        mock_api_client.post.return_value = {
            "status_code": 200,
            "body": {"data": {"id": "prop1", "status": "updated"}},
        }

        data = {"proposal_id": "prop1", "title": "Updated Promo"}
        result = await promo_service.edit_proposal("user123", data)

        mock_api_client.post.assert_called_once()
        assert result == {"data": {"id": "prop1", "status": "updated"}}

    def test_build_promo_url_without_prefix(self, promo_service: Client1cPromoService) -> None:
        """Test _build_promo_url adds promo/ prefix when missing."""
        url = promo_service._build_promo_url("proposal/status")
        assert url == "promo/proposal/status"

    def test_build_promo_url_with_prefix(self, promo_service: Client1cPromoService) -> None:
        """Test _build_promo_url preserves promo/ prefix when present."""
        url = promo_service._build_promo_url("promo/proposal/status")
        assert url == "promo/proposal/status"

    def test_build_cells_url_without_prefix(self, promo_service: Client1cPromoService) -> None:
        """Test _build_cells_url adds cells/ prefix when missing."""
        url = promo_service._build_cells_url("available")
        assert url == "cells/available"

    def test_build_cells_url_with_prefix(self, promo_service: Client1cPromoService) -> None:
        """Test _build_cells_url preserves cells/ prefix when present."""
        url = promo_service._build_cells_url("cells/available")
        assert url == "cells/available"
