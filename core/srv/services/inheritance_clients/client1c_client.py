"""1C HTTP клиент использующий подход наследования."""

from typing import Any, Dict, Union

from loguru import logger

from core.utils.api_client import BaseAPIClient


class Client1cHttpClient(BaseAPIClient):
    """HTTP клиент для API 1C использующий подход наследования."""

    def __init__(self, base_url: str = None, headers: Dict[str, str] = None):
        super().__init__(base_url=base_url, headers=headers, timeout=30.0)

    async def get_1c(self, endpoint: str, method_result=None, params: Dict[str, Any] = None) -> Any:
        """Выполнить GET запрос к сервису 1C."""
        try:
            response = await self.get(endpoint, params=params)

            if response.get("status_code") == 200:
                return response.get("body")
            else:
                logger.error(f"Ошибка GET запроса к сервису 1C: {response.get('status_code')}")
                return None

        except Exception as e:
            logger.error(f"Ошибка GET запроса к сервису 1C для {endpoint}: {str(e)}")
            return None

    async def post_1c(self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None) -> Any:
        """Выполнить POST запрос к сервису 1C."""
        try:
            if isinstance(data, (dict, list)):
                response = await self.post(endpoint, json=data, params=params)
            else:
                response = await self.post(endpoint, data=data, params=params)

            if response.get("status_code") == 200:
                return response.get("body")
            else:
                logger.error(f"1C POST error: {response.get('status_code')}")
                return None

        except Exception as e:
            logger.error(f"1C POST request error for {endpoint}: {str(e)}")
            return None

    async def put_1c(self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None) -> Any:
        """Выполнить PUT запрос к сервису 1C."""
        try:
            if isinstance(data, (dict, list)):
                response = await self.put(endpoint, json=data, params=params)
            else:
                response = await self.put(endpoint, data=data, params=params)

            if response.get("status_code") == 200:
                return response.get("body")
            else:
                logger.error(f"1C PUT error: {response.get('status_code')}")
                return None

        except Exception as e:
            logger.error(f"1C PUT request error for {endpoint}: {str(e)}")
            return None

    async def delete_1c(self, endpoint: str, params: Dict[str, Any] = None) -> Any:
        """Выполнить DELETE запрос к сервису 1C."""
        try:
            response = await self.delete(endpoint, params=params)

            if response.get("status_code") == 200:
                return response.get("body")
            else:
                logger.error(f"1C DELETE error: {response.get('status_code')}")
                return None

        except Exception as e:
            logger.error(f"1C DELETE request error for {endpoint}: {str(e)}")
            return None

    async def patch_1c(self, endpoint: str, data: Union[Dict, list, str] = None, params: Dict[str, Any] = None) -> Any:
        """Выполнить PATCH запрос к сервису 1C."""
        try:
            if isinstance(data, (dict, list)):
                response = await self.patch(endpoint, json=data, params=params)
            else:
                response = await self.patch(endpoint, data=data, params=params)

            if response.get("status_code") == 200:
                return response.get("body")
            else:
                logger.error(f"1C PATCH error: {response.get('status_code')}")
                return None

        except Exception as e:
            logger.error(f"1C PATCH request error for {endpoint}: {str(e)}")
            return None
