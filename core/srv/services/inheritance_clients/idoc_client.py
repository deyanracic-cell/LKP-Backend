"""Idoc 1C HTTP клиент использующий подход наследования."""

import asyncio
from typing import Optional

from loguru import logger

from core.srv.api.idoc_1c import Idoc1C


class IdocHttpClient:
    """HTTP клиент для API Idoc 1C использующий подход наследования."""

    def __init__(self):
        self._idoc_client = Idoc1C()

    async def check_supplier_status(self, inn: str) -> Optional[bool]:
        """Проверка статуса поставщика в Idoc 1C."""
        try:
            logger.debug(f"Проверка статуса поставщика в Idoc1C для ИНН: {inn}")

            # Выполнение синхронного метода в пуле потоков для его асинхронного выполнения
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, self._idoc_client.check_is_supplier, inn)

            logger.debug(f"Статус поставщика в Idoc1C для ИНН {inn}: {result}")
            return result

        except Exception as e:
            logger.error(f"Ошибка API Idoc1C для ИНН: {inn}, ошибка: {str(e)}")
            return None
