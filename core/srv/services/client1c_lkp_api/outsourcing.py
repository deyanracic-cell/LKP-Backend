"""Outsourcing-специфичный сервис для работы с 1C API (раздел outsourcing/)."""

from typing import Any, Dict

from core.srv.services.client1c_lkp_api.core import CitiesApiClient, SupplierApiClient, UserApiClient
from core.srv.services.client_1c.services.client_1c import Client1cService, MethodResult


class Client1cOutsourcingService(Client1cService):
    """Специализированный сервис для работы с outsourcing эндпоинтами 1C API.

    Инкапсулирует префикс "outsourcing/" и предоставляет методы для аутсорсинга.
    При необходимости может использовать API-клиенты для общих сущностей
    (cities, supplier, user) из client1c_lkp_api.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._section_prefix = "outsourcing/"

        # Композиция API-клиентов для общих сущностей (если понадобятся)
        self._cities = CitiesApiClient(*args, **kwargs)
        self._supplier = SupplierApiClient(*args, **kwargs)
        self._user = UserApiClient(*args, **kwargs)

    def _build_url(self, endpoint: str) -> str:
        """Построить URL с префиксом outsourcing/."""
        if endpoint.startswith(self._section_prefix):
            return endpoint
        return f"{self._section_prefix}{endpoint}"

    async def get_applications(
        self, supplier_id: str, data: Dict[str, Any] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Получить список заявок на аутсорсинг."""
        return await self.post(self._build_url(f"applications/{supplier_id}/"), data, params)

    async def get_application_day_employees(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить сотрудников для планирования дня."""
        return await self.get(self._build_url(f"application/employees/{supplier_id}/"), MethodResult.Data, params)

    async def add_application_row(self, supplier_id: str, data: Dict[str, Any], params: Dict[str, Any] = None) -> Any:
        """Добавить строку заявки."""
        return await self.post(self._build_url(f"applications/row/{supplier_id}/"), data, params)

    async def add_application_day(self, supplier_id: str, data: Dict[str, Any]) -> Any:
        """Добавить заявку на день."""
        return await self.post(self._build_url(f"applications/day/{supplier_id}/"), data)

    async def get_statistic(self, supplier_id: str) -> Any:
        """Получить статистику по аутсорсингу."""
        return await self.get(self._build_url(f"statistic/{supplier_id}"), MethodResult.Data)

    async def get_employees_work_type(self) -> Any:
        """Получить типы работ сотрудников."""
        return await self.get(self._build_url("worktype"), MethodResult.Data)

    async def complete_application(self, supplier_id: str, data: Dict[str, Any]) -> Any:
        """Завершить заявку."""
        return await self.post(self._build_url(f"status/{supplier_id}/"), data)
