"""Merchandising-специфичный сервис для работы с 1C API (раздел merchandising/)."""

from typing import Any, Dict

from core.srv.services.client_1c.services.client_1c import Client1cService, MethodResult


class Client1cMerchandisingService(Client1cService):
    """Специализированный сервис для работы с merchandising эндпоинтами 1C API.

    Инкапсулирует префикс "merchandising/" и предоставляет методы для мерчендайзинга.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._section_prefix = "merchandising/"

    def _build_url(self, endpoint: str) -> str:
        """Построить URL с префиксом merchandising/."""
        if endpoint.startswith(self._section_prefix):
            return endpoint
        return f"{self._section_prefix}{endpoint}"

    async def get_merchandisers_list(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить список мерчендайзеров."""
        return await self.get(self._build_url(f"merchandisers/{supplier_id}"), MethodResult.Data, params)

    async def get_schedules(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить расписания мерчендайзеров."""
        return await self.get(self._build_url(f"schedules/{supplier_id}"), MethodResult.Data, params)

    async def get_report(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить отчет по мерчендайзингу."""
        return await self.get(self._build_url(f"report/{supplier_id}"), MethodResult.Data, params)
