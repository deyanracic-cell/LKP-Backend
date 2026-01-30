"""API-клиенты для работы с core-сущностями 1C API."""

from typing import Any, Dict, Optional

from core.srv.services.client_1c.services.client_1c import Client1cService, MethodResult


class CitiesApiClient(Client1cService):
    """API-клиент для работы с городами из 1C."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._prefix = "core/"

    async def get_all(self) -> Any:
        """Получить список всех городов."""
        return await self.get(f"{self._prefix}cities", MethodResult.Data)


class UserApiClient(Client1cService):
    """API-клиент для работы с данными пользователей из 1C."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._prefix = "core/"

    async def get_segments(self, user_id: str) -> Any:
        """Получить сегменты пользователя."""
        return await self.get(f"{self._prefix}user/segments/{user_id}", MethodResult.Data)

    async def get_services(self, user_uuid: str) -> Any:
        """Получить сервисы пользователя."""
        return await self.get(f"{self._prefix}services/{user_uuid}", MethodResult.Data)

    async def get_suppliers(self, user_uuid: str) -> Any:
        """Получить поставщиков пользователя."""
        return await self.get(f"{self._prefix}user/suppliers/{user_uuid}", MethodResult.Data)


class SupplierApiClient(Client1cService):
    """API-клиент для работы с данными поставщиков из 1C."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._prefix = "core/"

    async def get_available_stores(self, supplier_id: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Получить доступные магазины для поставщика."""
        return await self.get(f"{self._prefix}supplier/availableStores/{supplier_id}", MethodResult.Data, params)

    async def get_available_segments(self, supplier_id: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Получить доступные сегменты для поставщика."""
        return await self.get(f"{self._prefix}supplier/availableSegments/{supplier_id}", MethodResult.Data, params)

    async def get_available_producers(self, supplier_id: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Получить доступных производителей для поставщика."""
        return await self.get(f"{self._prefix}supplier/availableProducers/{supplier_id}", MethodResult.Data, params)

    async def get_wares_groups(self, supplier_id: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Получить группы товаров для конкретного поставщика."""
        return await self.get(f"{self._prefix}supplier/{supplier_id}/wares_groups", MethodResult.Data, params)


class SegmentsApiClient(Client1cService):
    """API-клиент для работы с сегментами из 1C."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._prefix = "core/"

    async def get_all(self) -> Any:
        """Получить список всех сегментов."""
        return await self.get(f"{self._prefix}segments", MethodResult.Data)


class StoresApiClient(Client1cService):
    """API-клиент для работы с магазинами из 1C."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._prefix = "core/"

    async def get_all(self) -> Any:
        """Получить список всех магазинов."""
        return await self.get(f"{self._prefix}stores", MethodResult.Data)


class WaresGroupsApiClient(Client1cService):
    """API-клиент для работы с товарными группами из 1C."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._prefix = "core/"

    async def get_all(self) -> Any:
        """Получить список всех товарных групп."""
        return await self.get(f"{self._prefix}wares_groups", MethodResult.Data)
