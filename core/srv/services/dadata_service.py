"""DaData сервис использующий официальную библиотеку dadata."""

import asyncio
from typing import Any, Dict, List, Optional

from dadata import Dadata
from loguru import logger
from odmantic import query

from core.base.models import ExternalCredentials
from core.srv.config import TOKEN_DADATA
from core.srv.db.mongodb import engine
from core.srv.services.protocols import DaDataProtocol


class DaDataService(DaDataProtocol):
    """Сервис для взаимодействия с API DaData через официальную библиотеку."""

    def __init__(self):
        """Инициализация сервиса DaData с токеном из конфигурации."""
        self._dadata = None

    async def _get_token(self) -> str:
        """Получение токена из БД (последняя запись) или fallback на settings."""
        creds = await engine.find_one(ExternalCredentials, sort=query.desc(ExternalCredentials.updated_at))
        if creds and creds.token_dadata:
            logger.debug("Using DaData token from database")
            return creds.token_dadata
        logger.debug("Using DaData token from settings (fallback)")
        return TOKEN_DADATA

    def _get_dadata(self, token: str) -> Dadata:
        """Ленивая инициализация Dadata клиента."""
        if self._dadata is None:
            self._dadata = Dadata(token)
        return self._dadata

    async def suggest_party(self, inn: str, count: int = 10) -> Optional[List[Dict[str, Any]]]:
        """Получение предложений компании по INN из DaData.

        Args:
            inn: ИНН или текст для поиска компании
            count: Количество результатов (по умолчанию 10)

        Returns:
            Список предложений компаний или None при ошибке
        """
        try:
            logger.debug(f"Запрос к DaData для поиска: {inn}")

            token = await self._get_token()
            dadata = self._get_dadata(token)

            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, lambda: dadata.suggest("party", inn, count))

            logger.debug(f"Получено {len(result) if result else 0} предложений от DaData")
            return result

        except Exception as e:
            logger.error(f"Ошибка DaData API для запроса '{inn}': {str(e)}")
            return None

    async def find_bank(self, bic: str = None, inn: str = None) -> Optional[List[Dict[str, Any]]]:
        """Получение информации о банке по BIC или INN из DaData.

        Args:
            bic: БИК банка
            inn: ИНН банка

        Returns:
            Список банков или None при ошибке
        """
        try:
            if not bic and not inn:
                logger.warning("Ни BIC, ни INN не предоставлены для поиска банка")
                return None

            query = bic if bic else inn
            logger.debug(f"Запрос к DaData для банка: BIC={bic}, INN={inn}")

            token = await self._get_token()
            dadata = self._get_dadata(token)

            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, lambda: dadata.find_by_id("bank", query))

            logger.debug(f"Получено {len(result) if result else 0} банков от DaData")
            return result

        except Exception as e:
            logger.error(f"Ошибка DaData API для BIC: {bic}, INN: {inn}, ошибка: {str(e)}")
            return None
