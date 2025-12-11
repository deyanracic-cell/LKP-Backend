"""Outsourcing-специфичный сервис для работы с 1C API (раздел outsourcing/)."""

from typing import Any, Dict

from core.srv.services.client_1c.services.client_1c import Client1cService, MethodResult


class Client1cOutsourcingService(Client1cService):
    """Специализированный сервис для работы с outsourcing эндпоинтами 1C API.

    Этот сервис инкапсулирует работу с разделом "outsourcing/" API 1C,
    предоставляя удобные методы для типовых операций аутсорсинга.

    Все низкоуровневые HTTP-методы (get, post, put, delete, patch) унаследованы
    от базового Client1cService.

    Note: Используется в OutsourcingContainer для модулей аутсорсинга.
    """

    def __init__(self, *args, **kwargs):
        """Инициализировать Outsourcing сервис.

        Args:
            *args: Позиционные аргументы для базового Client1cService
            **kwargs: Именованные аргументы для базового Client1cService
        """
        super().__init__(*args, **kwargs)
        self._section_prefix = "outsourcing/"

    def _build_url(self, endpoint: str) -> str:
        """Построить URL с префиксом outsourcing/.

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

    async def get_applications(
        self, supplier_id: str, data: Dict[str, Any] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Получить список заявок на аутсорсинг.

        Args:
            supplier_id: ID поставщика
            data: Тело запроса с фильтрами
            params: Query-параметры (dateFrom, dateTo и др.)

        Returns:
            Данные заявок из 1C
        """
        endpoint = self._build_url(f"applications/{supplier_id}/")
        return await self.post(endpoint, data, params)

    async def get_application_day_employees(self, supplier_id: str, params: Dict[str, Any] = None) -> Any:
        """Получить сотрудников для планирования дня.

        Args:
            supplier_id: ID поставщика
            params: Query-параметры (dateFrom, dateTo, gender, store и др.)

        Returns:
            Данные сотрудников из 1C
        """
        endpoint = self._build_url(f"application/employees/{supplier_id}/")
        return await self.get(endpoint, MethodResult.Data, params)

    async def add_application_row(self, supplier_id: str, data: Dict[str, Any], params: Dict[str, Any] = None) -> Any:
        """Добавить строку заявки.

        Args:
            supplier_id: ID поставщика
            data: Данные заявки
            params: Query-параметры

        Returns:
            Данные ответа из 1C
        """
        endpoint = self._build_url(f"applications/row/{supplier_id}/")
        return await self.post(endpoint, data, params)

    async def add_application_day(self, supplier_id: str, data: Dict[str, Any]) -> Any:
        """Добавить заявку на день.

        Args:
            supplier_id: ID поставщика
            data: Данные заявки на день

        Returns:
            Данные ответа из 1C
        """
        endpoint = self._build_url(f"applications/day/{supplier_id}/")
        return await self.post(endpoint, data)

    async def get_statistic(self, supplier_id: str) -> Any:
        """Получить статистику по аутсорсингу.

        Args:
            supplier_id: ID поставщика

        Returns:
            Данные статистики из 1C
        """
        endpoint = self._build_url(f"statistic/{supplier_id}")
        return await self.get(endpoint, MethodResult.Data)

    async def get_employees_work_type(self) -> Any:
        """Получить типы работ сотрудников.

        Returns:
            Список типов работ из 1C
        """
        endpoint = self._build_url("worktype")
        return await self.get(endpoint, MethodResult.Data)

    async def complete_application(self, supplier_id: str, data: Dict[str, Any]) -> Any:
        """Завершить заявку.

        Args:
            supplier_id: ID поставщика
            data: Данные для завершения

        Returns:
            Данные ответа из 1C
        """
        endpoint = self._build_url(f"status/{supplier_id}/")
        return await self.post(endpoint, data)
