"""Tests for CommService."""

import pytest

from core.api.apps.auth.models import User
from core.api.apps.comm.exceptions import CommException
from core.api.apps.comm.service_v1 import CommService


class TestCommServiceGetUserSegments:
    """Tests for get_user_segments method."""

    async def test_get_user_segments_success(self, comm_service: CommService) -> None:
        """Test successful retrieval of user segments.

        Args:
            comm_service: CommService fixture with mocked dependencies
        """
        result = await comm_service.get_user_segments("test-user-id")

        assert result == ["segment1", "segment2"]
        comm_service._client1c.get_user_segments.assert_called_once_with("test-user-id")

    async def test_get_user_segments_with_error(
        self, comm_service: CommService, mock_client1c_protocol
    ) -> None:
        """Test error handling when 1C returns error.

        Args:
            comm_service: CommService fixture with mocked dependencies
            mock_client1c_protocol: Mocked Client1cProtocol
        """
        mock_client1c_protocol.get_user_segments.return_value = {"error": 1, "messages": ["Test error"]}

        with pytest.raises(CommException):
            await comm_service.get_user_segments("test-user-id")


class TestCommServiceGetUserSuppliers:
    """Tests for get_user_suppliers method."""

    async def test_get_user_suppliers_success(self, comm_service: CommService) -> None:
        """Test successful retrieval of user suppliers.

        Args:
            comm_service: CommService fixture with mocked dependencies
        """
        result = await comm_service.get_user_suppliers("test-user-id")

        assert result == {"suppliers": ["supplier1"], "currentSupplier": "supplier1"}
        comm_service._client1c.get_user_suppliers.assert_called_once_with("test-user-id")


class TestCommServiceGetStores:
    """Tests for get_stores method."""

    async def test_get_stores_success(self, comm_service: CommService) -> None:
        """Test successful retrieval of stores list.

        Args:
            comm_service: CommService fixture with mocked dependencies
        """
        result = await comm_service.get_stores()

        assert result == [{"id": "store1", "name": "Store 1"}]
        comm_service._client1c.get_stores.assert_called_once()


class TestCommServiceGetSegments:
    """Tests for get_segments method."""

    async def test_get_segments_success(self, comm_service: CommService) -> None:
        """Test successful retrieval of segments list.

        Args:
            comm_service: CommService fixture with mocked dependencies
        """
        result = await comm_service.get_segments()

        assert result == [{"id": "seg1", "name": "Segment 1"}]
        comm_service._client1c.get_segments.assert_called_once()


class TestCommServiceGetWaresGroups:
    """Tests for get_wares_groups method."""

    async def test_get_wares_groups_success(self, comm_service: CommService) -> None:
        """Test successful retrieval of wares groups list.

        Args:
            comm_service: CommService fixture with mocked dependencies
        """
        result = await comm_service.get_wares_groups()

        assert result == [{"id": "wg1", "name": "Wares Group 1"}]
        comm_service._client1c.get_wares_groups.assert_called_once()


class TestCommServiceGetAvailableStores:
    """Tests for get_available_stores method."""

    async def test_get_available_stores_success(self, comm_service: CommService) -> None:
        """Test successful retrieval of available stores for supplier.

        Args:
            comm_service: CommService fixture with mocked dependencies
        """
        result = await comm_service.get_available_stores("supplier1")

        assert result == [{"id": "as1", "name": "Available Store 1"}]
        comm_service._client1c.get_available_stores.assert_called_once_with("supplier1")


class TestCommServiceGetAvailableWaresgroups:
    """Tests for get_available_waresgroups method."""

    async def test_get_available_waresgroups_success(self, comm_service: CommService) -> None:
        """Test successful retrieval of available wares groups for supplier.

        Args:
            comm_service: CommService fixture with mocked dependencies
        """
        result = await comm_service.get_available_waresgroups("supplier1")

        assert result == [{"id": "aseg1", "name": "Available Segment 1"}]
        comm_service._client1c.get_available_segments.assert_called_once_with("supplier1")


class TestCommServiceGetAvailableProducers:
    """Tests for get_available_producers method."""

    async def test_get_available_producers_success(self, comm_service: CommService) -> None:
        """Test successful retrieval of available producers for supplier.

        Args:
            comm_service: CommService fixture with mocked dependencies
        """
        result = await comm_service.get_available_producers("supplier1")

        assert result == [{"id": "prod1", "name": "Producer 1"}]
        comm_service._client1c.get_available_producers.assert_called_once_with("supplier1")


class TestCommServiceGetAvailableTempModes:
    """Tests for get_available_temp_modes method."""

    async def test_get_available_temp_modes_success(self, comm_service: CommService) -> None:
        """Test successful retrieval of available temp modes for supplier.

        Args:
            comm_service: CommService fixture with mocked dependencies
        """
        result = await comm_service.get_available_temp_modes("supplier1")

        assert result == [{"id": "temp1", "name": "Temp Mode 1"}]
        comm_service._client1c.get_endpoint.assert_called_once_with(
            "scheduleDelivery/supplier/availableTempModes/supplier1"
        )


class TestCommServiceSetCurrentSupplier:
    """Tests for set_current_supplier method."""

    async def test_set_current_supplier_success(
        self, comm_service: CommService, mock_user: User, mock_user_repository
    ) -> None:
        """Test successful setting of current supplier.

        Args:
            comm_service: CommService fixture with mocked dependencies
            mock_user: Mock user fixture
            mock_user_repository: Mocked UserMongoRepository
        """
        mock_user_repository.get_user_by_id.return_value = mock_user
        new_supplier = {"id": "supplier2", "name": "Test Supplier 2"}

        await comm_service.set_current_supplier("test_user@example.com", new_supplier)

        mock_user_repository.get_user_by_id.assert_called_once_with("test_user@example.com")
        mock_user_repository.save_user.assert_called_once_with(mock_user)
        assert mock_user.current_supplier == new_supplier


class TestCommServiceGetWaresGroupsFromSuppliers:
    """Tests for get_wares_groups_from_suppliers method."""

    async def test_get_wares_groups_from_suppliers_success(
        self, comm_service: CommService, mock_user: User
    ) -> None:
        """Test successful retrieval of wares groups from specific supplier.

        Args:
            comm_service: CommService fixture with mocked dependencies
            mock_user: Mock user fixture
        """
        result = await comm_service.get_wares_groups_from_suppliers("supplier1", mock_user)

        assert result == [{"id": "swg1", "name": "Supplier Wares Group 1"}]
        comm_service._client1c.get_supplier_wares_groups.assert_called_once_with("supplier1")

    async def test_get_wares_groups_from_suppliers_unauthorized(
        self, comm_service: CommService, mock_user: User
    ) -> None:
        """Test error when requesting wares groups from unauthorized supplier.

        Args:
            comm_service: CommService fixture with mocked dependencies
            mock_user: Mock user fixture
        """
        with pytest.raises(Exception, match="Указан недоступный контрагент"):
            await comm_service.get_wares_groups_from_suppliers("unauthorized_supplier", mock_user)

    async def test_get_wares_groups_from_suppliers_1c_error(
        self, comm_service: CommService, mock_user: User, mock_client1c_protocol
    ) -> None:
        """Test error handling when 1C returns error for supplier wares groups.

        Args:
            comm_service: CommService fixture with mocked dependencies
            mock_user: Mock user fixture
            mock_client1c_protocol: Mocked Client1cProtocol
        """
        mock_client1c_protocol.get_supplier_wares_groups.return_value = {
            "error": 1,
            "messages": ["1C error"],
        }

        with pytest.raises(Exception, match="Ошибка на стороне 1с"):
            await comm_service.get_wares_groups_from_suppliers("supplier1", mock_user)

