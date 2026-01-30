"""Invoices-специфичный сервис для работы с 1C API (раздел invoices/)."""

from typing import Any, Dict, Optional

from core.srv.services.client_1c.services.client_1c import Client1cService, MethodResult
from core.srv.services.client1c_lkp_api.core import CitiesApiClient, SupplierApiClient


class Client1cInvoicesService(Client1cService):
    """Специализированный сервис для работы с invoices эндпоинтами 1C API.

    Инкапсулирует префикс "invoices/" и предоставляет методы для работы с накладными,
    реестрами накладных и статистикой. При необходимости может использовать API-клиенты
    для общих сущностей (cities, supplier) из client1c_lkp_api.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._section_prefix = "invoices/"

        # Композиция API-клиентов для общих сущностей (если понадобятся)
        self._cities = CitiesApiClient(*args, **kwargs)
        self._supplier = SupplierApiClient(*args, **kwargs)

    def _build_url(self, endpoint: str) -> str:
        """Построить URL с префиксом invoices/."""
        if endpoint.startswith(self._section_prefix):
            return endpoint
        return f"{self._section_prefix}{endpoint}"

    async def get_filters(
        self,
        supplier_id: Optional[str],
        date_from: Optional[str],
        date_to: Optional[str],
        with_errors: bool,
        params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Получить списки доступных значений фильтров."""
        return await self.get(
            self._build_url(f"filters/{supplier_id}/{date_from}/{date_to}/{with_errors}"), MethodResult.Data, params
        )

    async def get_invoices(
        self,
        supplier_id: Optional[str],
        date_from: Optional[str],
        date_to: Optional[str],
        with_errors: bool,
        params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Получить список накладных."""
        return await self.get(
            self._build_url(f"documents/invoices/{supplier_id}/{date_from}/{date_to}/{with_errors}"),
            MethodResult.Data,
            params,
        )

    async def get_invoices_excel(
        self,
        supplier_id: Optional[str],
        date_from: Optional[str],
        date_to: Optional[str],
        with_errors: bool,
        params: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Получить отчет Excel по накладным."""
        return await self.get(
            self._build_url(f"documents/invoicesExcel/{supplier_id}/{date_from}/{date_to}/{with_errors}"),
            MethodResult.Data,
            params,
        )

    async def get_invoice(self, invoice_id: Optional[str]) -> Any:
        """Получить данные накладной по ID."""
        return await self.get(self._build_url(f"documents/invoices/{invoice_id}"), MethodResult.Data)

    async def get_invoice_excel(self, invoice_id: str) -> Any:
        """Получить счет-фактуру Excel по накладной."""
        return await self.get(self._build_url(f"documents/invoicesExcel/{invoice_id}"), MethodResult.Data)

    async def get_registers(
        self, supplier_id: Optional[str], date_from: Optional[str], date_to: Optional[str]
    ) -> Any:
        """Получить список реестров накладных."""
        return await self.get(
            self._build_url(f"documents/registers/{supplier_id}/{date_from}/{date_to}"), MethodResult.Data
        )

    async def get_register(self, register_id: Optional[str]) -> Any:
        """Получить данные реестра накладных по ID."""
        return await self.get(self._build_url(f"documents/registers/{register_id}"), MethodResult.Data)

    async def get_statistic(self, supplier_id: Optional[str]) -> Any:
        """Получить статистику сервиса."""
        return await self.get(self._build_url(f"statistic/{supplier_id}"), MethodResult.Data)

    async def add_register(self, data: Dict[str, Any]) -> Any:
        """Создать реестр накладных."""
        return await self.post(self._build_url("documents/registers"), data)

    async def save_register(self, register_id: Optional[str], data: Dict[str, Any]) -> Any:
        """Изменить существующий реестр накладных."""
        return await self.put(self._build_url(f"documents/registers/{register_id}"), data)

    async def delete_register(self, register_id: str) -> Any:
        """Удалить реестр накладных."""
        return await self.delete(self._build_url(f"documents/registers/{register_id}"))

    async def send_register(self, register_id: str) -> Any:
        """Отправить реестр накладных на обработку в бухгалтерию."""
        return await self.put(self._build_url(f"documents/registers/{register_id}/send"))

    async def check_documents(self, register_id: str, data: Dict[str, Any]) -> Any:
        """Проверить возможность добавления ПН в реестр."""
        return await self.post(self._build_url(f"documents/registers/{register_id}/check_invoices"), data)
