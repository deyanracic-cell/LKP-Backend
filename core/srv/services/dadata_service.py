"""DaData сервис использующий подход наследования."""

import json
from typing import Any, Dict, List, Optional

from loguru import logger

from core.srv.services.protocols import DaDataProtocol, HttpClientProtocol


class DaDataService(DaDataProtocol):
    """Сервис для взаимодействия с API DaData."""

    def __init__(self, http_client: HttpClientProtocol, base_url: str = "https://suggestions.dadata.ru"):
        self._http_client = http_client
        self._base_url = base_url

    def _get_url(self, endpoint: str) -> str:
        """Построить полную URL для endpoint."""
        return f"{self._base_url.rstrip('/')}/{endpoint.lstrip('/')}"

    async def suggest_party(self, inn: str, count: int = 10) -> Optional[List[Dict[str, Any]]]:
        """Получение предложений компании по INN из DaData."""
        try:
            url = self._get_url("suggestions/api/4_1/rs/suggest/party")
            payload = {"query": inn, "count": count}

            logger.debug(f"Запрос к DaData для INN: {inn}")
            response = await self._http_client.post(url=url, json=payload)

            if response.get("status_code") == 200:
                response_data = json.loads(response["body"]) if isinstance(response["body"], str) else response["body"]
                result = response_data.get("suggestions", [])
                logger.debug(f"Длина ответа DaData: {len(result)}")
                return result
            else:
                logger.error(f"Ошибка DaData API для INN: {inn}, статус: {response.get('status_code')}")
                return None

        except Exception as e:
            logger.error(f"Ошибка DaData API для INN: {inn}, ошибка: {str(e)}")
            return None

    async def find_bank(self, bic: str = None, inn: str = None) -> Optional[List[Dict[str, Any]]]:
        """Получение информации о банке по BIC или INN из DaData."""
        try:
            url = self._get_url("suggestions/api/4_1/rs/findById/bank")

            if bic:
                payload = {"query": bic}
            elif inn:
                payload = {"query": inn}
            else:
                logger.warning("Ни BIC, ни INN не предоставлены для поиска банка")
                return None

            logger.debug(f"Запрос к DaData для BIC: {bic}, INN: {inn}")
            response = await self._http_client.post(url=url, json=payload)

            if response.get("status_code") == 200:
                response_data = json.loads(response["body"]) if isinstance(response["body"], str) else response["body"]
                result = response_data.get("suggestions", [])
                logger.debug(f"Длина ответа DaData: {len(result)}")
                return result
            else:
                logger.error(f"Ошибка DaData API для BIC: {bic}, INN: {inn}, статус: {response.get('status_code')}")
                return None

        except Exception as e:
            logger.error(f"Ошибка DaData API для BIC: {bic}, INN: {inn}, ошибка: {str(e)}")
            return None
