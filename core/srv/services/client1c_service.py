"""Core-специфичный сервис для работы с 1C API (раздел core/)."""

from typing import Any, Dict, Union

from core.srv.services.client_1c.services.client_1c import Client1cService, MethodResult


class Client1cBusinessService(Client1cService):
    """Специализированный сервис для работы с core эндпоинтами 1C API.

    Инкапсулирует работу с разделом "core/" API 1C: города, сервисы, сегменты пользователей.
    Используется в ExternalServicesContainer для auth, registration, form_supplier.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._section_prefix = "core/"

    def _build_url(self, endpoint: str) -> str:
        """Построить URL с префиксом core/."""
        if endpoint.startswith(self._section_prefix):
            return endpoint
        return f"{self._section_prefix}{endpoint}"

    async def get_cities(self) -> Any:
        """Получить список городов из 1C."""
        return await self.get(self._build_url("cities"), MethodResult.Data)

    async def get_user_segments(self, user_id: str) -> Any:
        """Получить сегменты пользователя из 1C."""
        return await self.get(self._build_url(f"user/segments/{user_id}"), MethodResult.Data)

    async def get_user_services(self, user_uuid: str) -> Any:
        """Получить сервисы пользователя из 1C."""
        return await self.get(self._build_url(f"services/{user_uuid}"), MethodResult.Data)

    async def get_user_suppliers(self, user_uuid: str) -> Any:
        """Получить поставщиков пользователя из 1C."""
        return await self.get(self._build_url(f"user/suppliers/{user_uuid}"), MethodResult.Data)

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
