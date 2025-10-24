"""Diadoc сервис использующий."""

import asyncio
from typing import Any, Dict, List

from loguru import logger

from core.srv.api.diadoc import Diadoc
from core.srv.services.protocols import DiadocProtocol


class DiadocService(DiadocProtocol):
    """Сервис для взаимодействия с Diadoc API"""

    def __init__(self, **kwargs):
        """Инициализация сервиса Diadoc."""
        # Ленивая инициализация для избежания проблем с credentials при старте
        self._diadoc = None

    def _get_diadoc(self):
        """Ленивая инициализация Diadoc для избежания проблем при старте."""
        if self._diadoc is None:
            self._diadoc = Diadoc()
        return self._diadoc

    async def authenticate(self) -> str:
        """Аутентификация в Diadoc API."""
        try:
            logger.debug("Аутентификация в Diadoc")

            diadoc = self._get_diadoc()
            # Токен уже получен в __init__ через authorize()
            logger.debug("Аутентификация Diadoc успешна")
            return diadoc.token

        except Exception as e:
            logger.error(f"Ошибка аутентификации Diadoc: {str(e)}")
            raise

    async def get_counteragents(self, box_id: str, query: str) -> List[Dict[str, Any]]:
        """Получить контрагентов по box_id и запросу."""
        try:
            logger.debug(f"Запрос контрагентов Diadoc для box_id: {box_id}, query: {query}")

            # Выполняем синхронный вызов в пуле потоков для асинхронности
            diadoc = self._get_diadoc()
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, lambda: diadoc.get_counteragents(box_id, query))

            logger.debug(f"Получено контрагентов Diadoc: {len(result) if result else 0}")
            return result

        except Exception as e:
            logger.error(f"Ошибка запроса контрагентов Diadoc: {str(e)}")
            return []

    async def get_my_counteragents(self, query: str) -> List[Dict[str, Any]]:
        """Получить моих контрагентов по запросу."""
        try:
            logger.debug(f"Запрос моих контрагентов Diadoc для query: {query}")

            # Выполняем синхронный вызов в пуле потоков для асинхронности
            diadoc = self._get_diadoc()
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, lambda: diadoc.get_my_counteragents(query))

            logger.debug(f"Получено моих контрагентов Diadoc: {len(result.get('Counteragents', [])) if result else 0}")
            return result

        except Exception as e:
            logger.error(f"Ошибка запроса моих контрагентов Diadoc: {str(e)}")
            return {"Counteragents": []}
