"""Базовый класс для HTTP клиентов внешних сервисов."""

import asyncio
from typing import Any, Dict, List, Union

from loguru import logger

from core.srv.func.http_client import AsyncBaseApi


class BaseAPIClient:
    """Базовый класс для HTTP клиентов внешних сервисов с обработкой ошибок и логированием."""

    def __init__(self, base_url: str = None, headers: Dict[str, str] = None, timeout: float = 30.0):
        """Initialize HTTP client.

        Args:
            base_url: Базовая URL для API запросов
            headers: заголовки по умолчанию для всех запросов
            timeout: Таймаут запроса в секундах
        """
        self.base_url = base_url.rstrip("/") if base_url else ""
        self.timeout = timeout
        self._http_client = AsyncBaseApi(headers=headers or {})

    def _build_url(self, endpoint: str) -> str:
        """Построить полную URL из endpoint."""
        if endpoint.startswith("http"):
            return endpoint
        endpoint = endpoint.lstrip("/")
        return f"{self.base_url}/{endpoint}" if self.base_url else endpoint

    async def _handle_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Обработать и валидировать HTTP ответ."""
        if response.get("error"):
            logger.error(f"HTTP request error: {response['error']}")
            raise Exception(f"HTTP request failed: {response['error']}")

        status_code = response.get("status_code")
        if status_code and status_code >= 400:
            logger.error(f"HTTP error {status_code}: {response.get('body')}")
            raise Exception(f"HTTP error {status_code}")

        return response

    async def get(self, endpoint: str, headers: Dict[str, str] = None, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Выполнить GET запрос."""
        url = self._build_url(endpoint)
        try:
            response = await asyncio.wait_for(
                self._http_client.get(url=url, headers=headers, params=params), timeout=self.timeout
            )
            return await self._handle_response(response)
        except asyncio.TimeoutError:
            logger.error(f"GET request timeout for URL: {url}")
            raise Exception(f"Request timeout for {url}")

    async def post(
        self,
        endpoint: str,
        headers: Dict[str, str] = None,
        params: Dict[str, Any] = None,
        data: str = None,
        json: Union[Dict, List] = None,
    ) -> Dict[str, Any]:
        """Выполнить POST запрос."""
        url = self._build_url(endpoint)
        try:
            response = await asyncio.wait_for(
                self._http_client.post(url=url, headers=headers, params=params, data=data, json=json),
                timeout=self.timeout,
            )
            return await self._handle_response(response)
        except asyncio.TimeoutError:
            logger.error(f"POST request timeout for URL: {url}")
            raise Exception(f"Request timeout for {url}")

    async def put(
        self,
        endpoint: str,
        headers: Dict[str, str] = None,
        params: Dict[str, Any] = None,
        data: str = None,
        json: Union[Dict, List] = None,
    ) -> Dict[str, Any]:
        """Выполнить PUT запрос."""
        url = self._build_url(endpoint)
        try:
            response = await asyncio.wait_for(
                self._http_client.put(url=url, headers=headers, params=params, data=data, json=json),
                timeout=self.timeout,
            )
            return await self._handle_response(response)
        except asyncio.TimeoutError:
            logger.error(f"PUT request timeout for URL: {url}")
            raise Exception(f"Request timeout for {url}")

    async def delete(
        self, endpoint: str, headers: Dict[str, str] = None, params: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Выполнить DELETE запрос."""
        url = self._build_url(endpoint)
        try:
            response = await asyncio.wait_for(
                self._http_client.delete(url=url, headers=headers, params=params), timeout=self.timeout
            )
            return await self._handle_response(response)
        except asyncio.TimeoutError:
            logger.error(f"DELETE request timeout for URL: {url}")
            raise Exception(f"Request timeout for {url}")

    async def patch(
        self,
        endpoint: str,
        headers: Dict[str, str] = None,
        params: Dict[str, Any] = None,
        data: str = None,
        json: Union[Dict, List] = None,
    ) -> Dict[str, Any]:
        """Выполнить PATCH запрос."""
        url = self._build_url(endpoint)
        try:
            response = await asyncio.wait_for(
                self._http_client.patch(url=url, headers=headers, params=params, data=data, json=json),
                timeout=self.timeout,
            )
            return await self._handle_response(response)
        except asyncio.TimeoutError:
            logger.error(f"PATCH request timeout for URL: {url}")
            raise Exception(f"Request timeout for {url}")
