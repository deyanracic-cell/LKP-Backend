"""Высокоуровневый сервис Client1C с бизнес-методами."""

from typing import Any, Dict, Union

from core.srv.services.client_1c.services.client_1c import Client1cService, MethodResult


class Client1cBusinessService(Client1cService):
    """Высокоуровневый сервис 1C с бизнес-специфичными методами.

    Этот сервис расширяет базовый Client1cService высокоуровневыми бизнес-методами
    для типовых операций с 1C, таких как получение городов, сервисов пользователя и т.д.

    Все низкоуровневые HTTP-методы (get, post, put, delete, patch) унаследованы
    от базового класса.

    Note: Используется в ExternalServicesContainer для модулей с бизнес-логикой (auth и др.)
    """

    async def get_cities(self) -> Any:
        """Получить список городов из 1C.

        Returns:
            Данные городов из 1C
        """
        return await self.get("core/cities", MethodResult.Data)

    async def get_user_segments(self, user_id: str) -> Any:
        """Получить сегменты пользователя из 1C.

        Args:
            user_id: ID пользователя

        Returns:
            Данные сегментов пользователя
        """
        return await self.get(f"core/user/segments/{user_id}", MethodResult.Data)

    async def get_user_services(self, user_uuid: str) -> Any:
        """Получить сервисы пользователя из 1C.

        Args:
            user_uuid: UUID пользователя

        Returns:
            Данные сервисов пользователя
        """
        return await self.get(f"core/services/{user_uuid}", MethodResult.Data)

    async def get_user_suppliers(self, user_uuid: str) -> Any:
        """Получить поставщиков пользователя из 1C.

        Args:
            user_uuid: UUID пользователя

        Returns:
            Данные поставщиков пользователя
        """
        return await self.get(f"core/user/suppliers/{user_uuid}", MethodResult.Data)

    async def get_endpoint(
        self, endpoint: str, method_result: MethodResult = MethodResult.Data, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный GET для любых endpoint'ов 1C.

        Args:
            endpoint: Путь к API endpoint
            method_result: Тип возвращаемого результата
            params: Query-параметры

        Returns:
            Данные ответа
        """
        return await self.get(endpoint, method_result, params)

    async def post_endpoint(
        self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный POST для любых endpoint'ов 1C.

        Args:
            endpoint: Путь к API endpoint
            data: Данные тела запроса
            params: Query-параметры

        Returns:
            Данные ответа
        """
        return await self.post(endpoint, data, params)

    async def put_endpoint(
        self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный PUT для любых endpoint'ов 1C.

        Args:
            endpoint: Путь к API endpoint
            data: Данные тела запроса
            params: Query-параметры

        Returns:
            Данные ответа
        """
        return await self.put(endpoint, data, params)

    async def delete_endpoint(self, endpoint: str, params: Dict[str, Any] = None) -> Any:
        """Универсальный DELETE для любых endpoint'ов 1C.

        Args:
            endpoint: Путь к API endpoint
            params: Query-параметры

        Returns:
            Данные ответа
        """
        return await self.delete(endpoint, params)

    async def patch_endpoint(
        self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None
    ) -> Any:
        """Универсальный PATCH для любых endpoint'ов 1C.

        Args:
            endpoint: Путь к API endpoint
            data: Данные тела запроса
            params: Query-параметры

        Returns:
            Данные ответа
        """
        return await self.patch(endpoint, data, params)
