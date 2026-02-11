"""Тесты для CommService."""

from unittest.mock import AsyncMock, patch

import pytest

from core.api.apps.auth.models import User
from core.api.apps.comm.exceptions import CommException
from core.api.apps.comm.service_v1 import CommService


class TestCommServiceGetUserSegments:
    """Тесты для метода get_user_segments."""

    async def test_get_user_segments_success(self, comm_service: CommService) -> None:
        """Тест успешного получения сегментов пользователя.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
        """
        result = await comm_service.get_user_segments("test-user-id")

        assert result == ["segment1", "segment2"]
        comm_service._client1C.get_user_segments.assert_called_once_with("test-user-id")

    async def test_get_user_segments_with_error(self, comm_service: CommService, mock_client1c_protocol) -> None:
        """Тест обработки ошибки при возврате ошибки от 1C.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
            mock_client1c_protocol: мок Client1cProtocol
        """
        mock_client1c_protocol.get_user_segments.return_value = {
            "error": 1,
            "messages": ["Test error"],
        }

        with pytest.raises(CommException):
            await comm_service.get_user_segments("test-user-id")


class TestCommServiceGetUserSuppliers:
    """Тесты для метода get_user_suppliers."""

    async def test_get_user_suppliers_success(self, comm_service: CommService) -> None:
        """Тест успешного получения поставщиков пользователя.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
        """
        result = await comm_service.get_user_suppliers("test-user-id")

        assert result == {"suppliers": ["supplier1"], "currentSupplier": "supplier1"}
        comm_service._client1C.get_user_suppliers.assert_called_once_with("test-user-id")


class TestCommServiceGetStores:
    """Тесты для метода get_stores."""

    async def test_get_stores_success(self, comm_service: CommService) -> None:
        """Тест успешного получения списка магазинов.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
        """
        result = await comm_service.get_stores()

        assert result == [{"id": "store1", "name": "Store 1"}]
        comm_service._client1C.get_stores.assert_called_once()


class TestCommServiceGetSegments:
    """Тесты для метода get_segments."""

    async def test_get_segments_success(self, comm_service: CommService) -> None:
        """Тест успешного получения списка сегментов.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
        """
        result = await comm_service.get_segments()

        assert result == [{"id": "seg1", "name": "Segment 1"}]
        comm_service._client1C.get_segments.assert_called_once()


class TestCommServiceGetWaresGroups:
    """Тесты для метода get_wares_groups."""

    async def test_get_wares_groups_success(self, comm_service: CommService) -> None:
        """Тест успешного получения списка групп товаров.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
        """
        result = await comm_service.get_wares_groups()

        assert result == [{"id": "wg1", "name": "Wares Group 1"}]
        comm_service._client1C.get_wares_groups.assert_called_once()


class TestCommServiceGetAvailableStores:
    """Тесты для метода get_available_stores."""

    async def test_get_available_stores_success(self, comm_service: CommService) -> None:
        """Тест успешного получения доступных магазинов для поставщика.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
        """
        result = await comm_service.get_available_stores("supplier1")

        assert result == [{"id": "as1", "name": "Available Store 1"}]
        comm_service._client1C.get_available_stores.assert_called_once_with("supplier1")


class TestCommServiceGetAvailableWaresgroups:
    """Тесты для метода get_available_waresgroups."""

    async def test_get_available_waresgroups_success(self, comm_service: CommService) -> None:
        """Тест успешного получения доступных групп товаров для поставщика.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
        """
        result = await comm_service.get_available_waresgroups("supplier1")

        assert result == [{"id": "aseg1", "name": "Available Segment 1"}]
        comm_service._client1C.get_available_segments.assert_called_once_with("supplier1")


class TestCommServiceGetAvailableProducers:
    """Тесты для метода get_available_producers."""

    async def test_get_available_producers_success(self, comm_service: CommService) -> None:
        """Тест успешного получения доступных производителей для поставщика.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
        """
        result = await comm_service.get_available_producers("supplier1")

        assert result == [{"id": "prod1", "name": "Producer 1"}]
        comm_service._client1C.get_available_producers.assert_called_once_with("supplier1")


class TestCommServiceGetAvailableTempModes:
    """Тесты для метода get_available_temp_modes."""

    async def test_get_available_temp_modes_success(self, comm_service: CommService) -> None:
        """Тест успешного получения доступных температурных режимов для поставщика.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
        """
        result = await comm_service.get_available_temp_modes("supplier1")

        assert result == [{"id": "temp1", "name": "Temp Mode 1"}]
        comm_service._client1C.get_endpoint.assert_called_once_with(
            "scheduleDelivery/supplier/availableTempModes/supplier1"
        )


class TestCommServiceSetCurrentSupplier:
    """Тесты для метода set_current_supplier."""

    async def test_set_current_supplier_success(
        self, comm_service: CommService, mock_user: User, mock_user_repository
    ) -> None:
        """Тест успешной установки текущего поставщика.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
            mock_user: мок пользователя
            mock_user_repository: мок UserMongoRepository
        """
        mock_user_repository.get_user_by_id.return_value = mock_user
        new_supplier = {"id": "supplier2", "name": "Test Supplier 2"}

        with patch(
            "core.api.apps.comm.service_v1.sync_current_supplier_to_current_customer",
            new_callable=AsyncMock,
        ):
            await comm_service.set_current_supplier("test_user@example.com", new_supplier)

        mock_user_repository.get_user_by_id.assert_called_once_with("test_user@example.com")
        mock_user_repository.save_user.assert_called_once_with(mock_user)
        assert mock_user.current_supplier == new_supplier


class TestCommServiceGetWaresGroupsFromSuppliers:
    """Тесты для метода get_wares_groups_from_suppliers."""

    async def test_get_wares_groups_from_suppliers_success(self, comm_service: CommService, mock_user: User) -> None:
        """Тест успешного получения групп товаров от конкретного поставщика.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
            mock_user: мок пользователя
        """
        result = await comm_service.get_wares_groups_from_suppliers("supplier1", mock_user)

        assert result == [{"id": "swg1", "name": "Supplier Wares Group 1"}]
        comm_service._client1C.get_supplier_wares_groups.assert_called_once_with("supplier1")

    async def test_get_wares_groups_from_suppliers_unauthorized(
        self, comm_service: CommService, mock_user: User
    ) -> None:
        """Тест ошибки при запросе групп товаров от неавторизованного поставщика.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
            mock_user: мок пользователя
        """
        with pytest.raises(Exception, match="Указан недоступный контрагент"):
            await comm_service.get_wares_groups_from_suppliers("unauthorized_supplier", mock_user)

    async def test_get_wares_groups_from_suppliers_1c_error(
        self, comm_service: CommService, mock_user: User, mock_client1c_protocol
    ) -> None:
        """Тест обработки ошибки при возврате ошибки от 1C для групп товаров поставщика.

        Args:
            comm_service: фикстура CommService с мок-зависимостями
            mock_user: мок пользователя
            mock_client1c_protocol: мок Client1cProtocol
        """
        mock_client1c_protocol.get_supplier_wares_groups.return_value = {
            "error": 1,
            "messages": ["1C error"],
        }

        with pytest.raises(Exception, match="Ошибка на стороне 1с"):
            await comm_service.get_wares_groups_from_suppliers("supplier1", mock_user)
