"""Core-специфичный сервис для работы с 1C API (раздел core/)."""

from typing import Any, Dict, Union

from core.srv.services.client1c_lkp_api.core import (
    CitiesApiClient,
    SegmentsApiClient,
    StoresApiClient,
    SupplierApiClient,
    UserApiClient,
    WaresGroupsApiClient,
)
from core.srv.services.client_1c.services.client_1c import Client1cService, MethodResult


class Client1cBusinessService(Client1cService):
    """Специализированный сервис для работы с core эндпоинтами 1C API.

    Инкапсулирует работу с разделом "core/" API 1C через композицию специализированных
    API-клиентов для разных сущностей (города, сервисы, сегменты пользователей и т.д.).
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._section_prefix = "core/"

        # Композиция API-клиентов для разных сущностей
        self._cities = CitiesApiClient(*args, **kwargs)
        self._user = UserApiClient(*args, **kwargs)
        self._supplier = SupplierApiClient(*args, **kwargs)
        self._segments = SegmentsApiClient(*args, **kwargs)
        self._stores = StoresApiClient(*args, **kwargs)
        self._wares_groups = WaresGroupsApiClient(*args, **kwargs)

    def _build_url(self, endpoint: str) -> str:
        """Построить URL с префиксом core/."""
        if endpoint.startswith(self._section_prefix):
            return endpoint
        return f"{self._section_prefix}{endpoint}"

    async def get_cities(self) -> Any:
        """Получить список городов из 1C."""
        return await self._cities.get_all()

    async def get_user_segments(self, user_id: str) -> Any:
        """Получить сегменты пользователя из 1C."""
        return await self._user.get_segments(user_id)

    async def get_user_services(self, user_uuid: str) -> Any:
        """Получить сервисы пользователя из 1C."""
        return await self._user.get_services(user_uuid)

    async def get_user_suppliers(self, user_uuid: str) -> Any:
        """Получить поставщиков пользователя из 1C."""
        return await self._user.get_suppliers(user_uuid)

    async def get_stores(self) -> Any:
        """Получить список магазинов из 1C."""
        return await self._stores.get_all()

    async def get_segments(self) -> Any:
        """Получить список сегментов из 1C."""
        return await self._segments.get_all()

    async def get_wares_groups(self) -> Any:
        """Получить список групп товаров из 1C."""
        return await self._wares_groups.get_all()

    async def get_available_stores(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить доступные магазины для поставщика."""
        return await self._supplier.get_available_stores(supplier_id, params)

    async def get_available_segments(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить доступные сегменты для поставщика."""
        return await self._supplier.get_available_segments(supplier_id, params)

    async def get_available_producers(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить доступных производителей для поставщика."""
        return await self._supplier.get_available_producers(supplier_id, params)

    async def get_supplier_wares_groups(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить группы товаров для конкретного поставщика."""
        return await self._supplier.get_wares_groups(supplier_id, params)

    async def get_endpoint(
        self, endpoint: str, method_result: MethodResult = MethodResult.Data, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный GET для любых endpoint'ов 1C."""
        return await self.get(endpoint, method_result, params)

    async def post_endpoint(
        self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный POST для любых endpoint'ов 1C."""
        return await self.post(endpoint, data, params)

    async def put_endpoint(
        self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный PUT для любых endpoint'ов 1C."""
        return await self.put(endpoint, data, params)

    async def delete_endpoint(self, endpoint: str, params: Dict[str, Any] = None) -> Any:
        """Универсальный DELETE для любых endpoint'ов 1C."""
        return await self.delete(endpoint, params)

    async def patch_endpoint(
        self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный PATCH для любых endpoint'ов 1C."""
        return await self.patch(endpoint, data, params)
