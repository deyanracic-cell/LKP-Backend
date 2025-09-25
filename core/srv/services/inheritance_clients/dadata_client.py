"""DaData HTTP клиент использующий подход наследования."""

import json
from typing import Any, Dict, List, Optional

from loguru import logger

from core.srv.config import TOKEN_DADATA
from core.utils.api_client import BaseAPIClient


class DaDataHttpClient(BaseAPIClient):
    """HTTP клиент для API DaData использующий подход наследования."""

    def __init__(self):
        headers = {
            "Authorization": f"Token {TOKEN_DADATA}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        super().__init__(base_url="https://suggestions.dadata.ru", headers=headers, timeout=12.0)

    async def suggest_party(self, inn: str, count: int = 10) -> Optional[List[Dict[str, Any]]]:
        """Получение предложений компании по INN из DaData."""
        try:
            payload = {"query": inn, "count": count}

            logger.debug(f"Запрос к DaData для INN: {inn}")
            response = await self.post("suggestions/api/4_1/rs/suggest/party", json=payload)

            if response.get("status_code") == 200:
                body = response.get("body", {})
                if isinstance(body, str):
                    try:
                        response_data = json.loads(body)
                    except json.JSONDecodeError:
                        logger.error(f"Не удалось обработать ответ DaData для INN: {inn}")
                        return None
                else:
                    response_data = body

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
            if bic:
                payload = {"query": bic}
            elif inn:
                payload = {"query": inn}
            else:
                logger.warning("Ни BIC, ни INN не предоставлены для поиска банка")
                return None

            logger.debug(f"Запрос к DaData для BIC: {bic}, INN: {inn}")
            response = await self.post("suggestions/api/4_1/rs/findById/bank", json=payload)

            if response.get("status_code") == 200:
                body = response.get("body", {})
                if isinstance(body, str):
                    try:
                        response_data = json.loads(body)
                    except json.JSONDecodeError:
                        logger.error(f"Не удалось обработать ответ DaData для BIC: {bic}, INN: {inn}")
                        return None
                else:
                    response_data = body

                result = response_data.get("suggestions", [])
                logger.debug(f"Длина ответа DaData: {len(result)}")
                return result
            else:
                logger.error(f"Ошибка DaData API для BIC: {bic}, INN: {inn}, статус: {response.get('status_code')}")
                return None

        except Exception as e:
            logger.error(f"DaData bank API error for BIC: {bic}, INN: {inn}, error: {str(e)}")
            return None
