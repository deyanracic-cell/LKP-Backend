import abc
import logging
from typing import List

from core.api.apps.politics.exceptions import PoliticsException
from core.api.apps.politics.schemas.data import PoliticsData
from core.base.models import Politics
from core.srv.db.mongodb import engine

logger = logging.getLogger(__name__)


class AbstractPolitics(abc.ABC):
    """Абстрактный базовый класс для сервиса политик."""

    @abc.abstractmethod
    async def get_politics(self) -> List[PoliticsData]:
        """Метод для получения списка активных политик компании."""


class PoliticsService(AbstractPolitics):
    """Реализация сервиса политик."""

    async def get_politics(self) -> List[PoliticsData]:
        """
        Получить список активных политик компании, отсортированных по дате.

        Возвращает:
            List[PoliticsData]: Список политик компании

        Вызывает:
            PoliticsException: При ошибке получения данных
        """
        try:
            logger.info("Запрос списка активных политик компании")
            politics_items = await engine.find(Politics, Politics.enabled == True)  # noqa
            # Сортируем по дате создания (новые первыми)
            sorted_items = sorted(politics_items, key=lambda x: x.date, reverse=True)

            logger.info(f"Найдено {len(sorted_items)} активных политик")
            return [
                PoliticsData(
                    title=item.title,
                    innerHTML=item.innerHTML,
                    attachments=item.attachments or [],
                )
                for item in sorted_items
            ]
        except Exception as e:
            logger.error(f"Ошибка при получении списка политик: {str(e)}", exc_info=True)
            raise PoliticsException(f"Ошибка при получении списка политик: {str(e)}")
