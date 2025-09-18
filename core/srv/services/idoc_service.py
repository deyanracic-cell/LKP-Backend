"""Idoc 1C сервис с использованием HTTP-протокола."""

import json
from typing import Any, Dict, List, Optional

from loguru import logger

from core.srv.config import IDOC_1C_BASE_URL, IDOC_1C_PASSWORD, IDOC_1C_USER
from core.srv.services.http_client_adapter import HttpClientAdapter
from core.srv.services.protocols import IdocProtocol


class IdocService(IdocProtocol):
    """Сервис для взаимодействия с API Idoc 1C через HTTP-протокол."""

    def __init__(self, http_client: HttpClientAdapter = None):
        """Инициализация сервиса Idoc 1C.

        Args:
            http_client: HTTP-клиент для выполнения запросов. Если не передан, создается новый.
        """
        self._http_client = http_client or HttpClientAdapter()
        self._base_url = IDOC_1C_BASE_URL
        self._auth = (IDOC_1C_USER, IDOC_1C_PASSWORD)

    async def check_supplier_status(self, inn: str) -> Optional[bool]:
        """Проверка статуса поставщика в Idoc 1C.

        Args:
            inn: ИНН поставщика для проверки

        Returns:
            True если поставщик найден, False если не найден, None при ошибке
        """
        try:
            logger.debug(f"Checking supplier status in Idoc1C for INN: {inn}")

            response = await self._http_client.get(
                url=f"{self._base_url}/ExchangePortal/Supplier",
                params={"inn": inn},
                headers={"Authorization": f"Basic {self._encode_auth()}"},
            )

            if response.get("status_code") != 200:
                logger.error(f"Idoc1C API error for INN {inn}: {response.get('status_code')}")
                return None

            body = response.get("body", "")
            result = "is_supplier=true" in str(body).replace(" ", "")

            logger.debug(f"Idoc1C supplier status for INN {inn}: {result}")
            return result

        except Exception as e:
            logger.error(f"Ошибка API Idoc1C для INN: {inn}, ошибка: {str(e)}")
            return None

    async def get_transport_cities(self) -> Optional[List[Dict[str, Any]]]:
        """Получение списка городов доставки из Idoc 1C.

        Returns:
            Список городов доставки или None при ошибке
        """
        try:
            logger.debug("Получение списка городов доставки из Idoc1C")

            response = await self._http_client.get(
                url=f"{self._base_url}/ExchangePortal/TransportCities",
                headers={"Authorization": f"Basic {self._encode_auth()}"},
            )

            if response.get("status_code") != 200:
                logger.error(f"Idoc1C API error getting transport cities: {response.get('status_code')}")
                return None

            body = response.get("body")

            # Парсим JSON вручную, так как Idoc API возвращает text/html Content-Type
            if isinstance(body, str):
                try:
                    result = json.loads(body)
                except json.JSONDecodeError as e:
                    logger.error(f"Ошибка парсинга JSON ответа Idoc1C: {e}")
                    return None
            else:
                result = body

            logger.debug(f"Получено {len(result) if result else 0} городов из Idoc1C")
            return result

        except Exception as e:
            logger.error(f"Ошибка получения городов Idoc1C: {str(e)}")
            return None

    def _encode_auth(self) -> str:
        """Кодирование учетных данных для Basic Auth.

        Returns:
            Закодированная строка авторизации
        """
        import base64

        auth_string = f"{IDOC_1C_USER}:{IDOC_1C_PASSWORD}"
        return base64.b64encode(auth_string.encode()).decode()
