"""Idoc 1C сервис использующий подход наследования."""

import asyncio
from typing import Any, Dict, List, Optional

from loguru import logger

from core.srv.api.idoc_1c import Idoc1C
from core.srv.services.protocols import IdocProtocol


class IdocService(IdocProtocol):
    """Сервис для взаимодействия с API Idoc 1C."""

    def __init__(self):
        self._idoc_client = Idoc1C()

    async def check_supplier_status(self, inn: str) -> Optional[bool]:
        """Проверка статуса поставщика в Idoc 1C."""
        try:
            logger.debug(f"Checking supplier status in Idoc1C for INN: {inn}")

            # Выполнение синхронного метода в пуле потоков для его асинхронного выполнения
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, self._idoc_client.check_is_supplier, inn)

            logger.debug(f"Idoc1C supplier status for INN {inn}: {result}")
            return result

        except Exception as e:
            logger.error(f"Ошибка API Idoc1C для INN: {inn}, ошибка: {str(e)}")
            return None

    async def get_transport_cities(self) -> Optional[List[Dict[str, Any]]]:
        """Получение списка городов доставки из Idoc 1C."""
        try:
            logger.debug("Получение списка городов доставки из Idoc1C")

            # Запуск синхронного метода в пуле потоков для асинхронности
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, self._idoc_client.get_transport_cities)

            logger.debug(f"Получено {len(result) if result else 0} городов из Idoc1C")
            return result

        except Exception as e:
            logger.error(f"Ошибка получения городов Idoc1C: {str(e)}")
            return None
