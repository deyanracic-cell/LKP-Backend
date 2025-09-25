"""HTTP клиент адаптер для совместимости с протоколом."""

from typing import Any, Dict, List, Union

from core.srv.func.http_client import AsyncBaseApi
from core.srv.services.protocols import HttpClientProtocol


class HttpClientAdapter(HttpClientProtocol):
    """Адаптер, который оборачивает AsyncBaseApi для реализации HttpClientProtocol."""

    def __init__(self, headers: Dict[str, str] = None):
        self._client = AsyncBaseApi(headers=headers or {})

    async def get(self, url: str, headers: Dict[str, str] = None, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Выполнить GET запрос."""
        return await self._client.get(url=url, headers=headers, params=params)

    async def post(
        self,
        url: str,
        headers: Dict[str, str] = None,
        params: Dict[str, Any] = None,
        data: str = None,
        json: Union[Dict, List] = None,
    ) -> Dict[str, Any]:
        """Выполнить POST запрос."""
        return await self._client.post(url=url, headers=headers, params=params, data=data, json=json)

    async def put(
        self,
        url: str,
        headers: Dict[str, str] = None,
        params: Dict[str, Any] = None,
        data: str = None,
        json: Union[Dict, List] = None,
    ) -> Dict[str, Any]:
        """Выполнить PUT запрос."""
        return await self._client.put(url=url, headers=headers, params=params, data=data, json=json)

    async def delete(self, url: str, headers: Dict[str, str] = None, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Выполнить DELETE запрос."""
        return await self._client.delete(url=url, headers=headers, params=params)

    async def patch(
        self,
        url: str,
        headers: Dict[str, str] = None,
        params: Dict[str, Any] = None,
        data: str = None,
        json: Union[Dict, List] = None,
    ) -> Dict[str, Any]:
        """Выполнить PATCH запрос."""
        return await self._client.patch(url=url, headers=headers, params=params, data=data, json=json)
