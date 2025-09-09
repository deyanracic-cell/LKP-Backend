"""Diadoc сервис использующий подход наследования."""

import json
from typing import Any, Dict, List

from loguru import logger

from core.srv.services.protocols import DiadocProtocol, HttpClientProtocol


class DiadocService(DiadocProtocol):
    """Сервис для взаимодействия с Diadoc API."""

    def __init__(self, http_client: HttpClientProtocol, client_id: str, login: str, password: str, box_id: str):
        self._http_client = http_client
        self._base_url = "https://diadoc-api.kontur.ru"
        self._client_id = client_id
        self._login = login
        self._password = password
        self._box_id = box_id
        self._token = None

    async def authenticate(self) -> str:
        """Аутентификация в Diadoc API и получение токена доступа."""
        try:
            url = f"{self._base_url}/V3/Authenticate?type=password"
            headers = {"Authorization": f"DiadocAuth ddauth_api_client_id={self._client_id}"}
            payload = {"login": self._login, "password": self._password}

            logger.debug("Запуск аутентификации в Diadoc")
            response = await self._http_client.post(url=url, headers=headers, json=payload)

            if response.get("status_code") == 200:
                self._token = response.get("body", "").strip()
                logger.debug("Аутентификация Diadoc успешна")
                return self._token
            else:
                logger.error(f"Ошибка аутентификации Diadoc: {response.get('status_code')}")
                raise Exception(f"Ошибка аутентификации Diadoc: {response.get('status_code')}")

        except Exception as e:
            logger.error(f"Ошибка аутентификации Diadoc: {str(e)}")
            raise

    async def get_counteragents(self, box_id: str, query: str) -> List[Dict[str, Any]]:
        """Получить контрагентов по box_id и запросу."""
        if not self._token:
            await self.authenticate()

        try:
            url = f"{self._base_url}/V3/GetCounteragents"
            headers = {
                "Authorization": f"DiadocAuth ddauth_api_client_id={self._client_id},ddauth_token={self._token}",
                "Accept": "application/json",
            }
            params = {"myBoxId": box_id, "query": query}

            logger.debug(f"Запрос контрагентов Diadoc для box_id: {box_id}, query: {query}")
            response = await self._http_client.get(url=url, headers=headers, params=params)

            if response.get("status_code") == 200:
                body = response.get("body", {})
                if isinstance(body, str):
                    try:
                        result = json.loads(body)
                    except json.JSONDecodeError:
                        logger.error(f"Ошибка парсинга ответа Diadoc для query: {query}")
                        return []
                else:
                    result = body

                logger.debug(f"Получено {len(result)} контрагентов Diadoc")
                return result if isinstance(result, list) else [result]
            else:
                logger.error(f"Ошибка получения контрагентов Diadoc: {response.get('status_code')}")
                return []

        except Exception as e:
            logger.error(f"Ошибка запроса контрагентов Diadoc: {str(e)}")
            return []

    async def get_my_counteragents(self, query: str) -> List[Dict[str, Any]]:
        """Получить моих контрагентов по запросу."""
        return await self.get_counteragents(self._box_id, query)
