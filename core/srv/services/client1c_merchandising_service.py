"""Merchandising-специфичный сервис для работы с 1C API (раздел merchandising/)."""

from typing import Any, Dict

from core.srv.services.client_1c.services.client_1c import Client1cService, MethodResult


class Client1cMerchandisingService(Client1cService):
    """Специализированный сервис для работы с merchandising эндпоинтами 1C API.

    Этот сервис инкапсулирует работу с разделом "merchandising/" API 1C,
    предоставляя удобные методы для типовых операций мерчендайзинга.

    Все низкоуровневые HTTP-методы (get, post, put, delete, patch) унаследованы
    от базового Client1cService.

    Note: Используется в MerchandisingContainer для модулей мерчендайзинга.
    """

    def __init__(self, *args, **kwargs):
        """Инициализировать Merchandising сервис.

        Args:
            *args: Позиционные аргументы для базового Client1cService
            **kwargs: Именованные аргументы для базового Client1cService
        """
        super().__init__(*args, **kwargs)
        self._section_prefix = "merchandising/"

    def _build_url(self, endpoint: str) -> str:
        """Построить URL с префиксом merchandising/.

        Args:
            endpoint: Путь endpoint'а (без префикса раздела)

        Returns:
            Полный путь с префиксом раздела
        """
        # Если endpoint уже содержит префикс, не дублировать
        if endpoint.startswith(self._section_prefix):
            return endpoint
        # Иначе добавить префикс
        return f"{self._section_prefix}{endpoint}"

    async def get_merchandisers_list(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить список мерчендайзеров.

        Args:
            supplier_id: ID поставщика
            params: Query-параметры

        Returns:
            Список мерчендайзеров из 1C
        """
        endpoint = self._build_url(f"merchandisers/{supplier_id}")
        return await self.get(endpoint, MethodResult.Data, params)

    async def get_schedules(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить расписания мерчендайзеров.

        Args:
            supplier_id: ID поставщика
            params: Query-параметры (dateFrom, dateTo и др.)

        Returns:
            Данные расписаний из 1C
        """
        endpoint = self._build_url(f"schedules/{supplier_id}")
        return await self.get(endpoint, MethodResult.Data, params)

    async def get_report(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить отчет по мерчендайзингу.

        Args:
            supplier_id: ID поставщика
            params: Query-параметры

        Returns:
            Данные отчета из 1C
        """
        endpoint = self._build_url(f"report/{supplier_id}")
        return await self.get(endpoint, MethodResult.Data, params)
