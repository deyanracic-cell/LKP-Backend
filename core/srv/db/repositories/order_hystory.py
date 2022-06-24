from typing import Optional

from core.api.apps.undersupply.models import OrderHistory
from core.api.apps.undersupply.schemas.data import UndersupplyActualServiceLevelItem
from core.srv.db.mongodb import engine
from core.srv.db.repositories.core.base import BaseRepository


class OrderHistoryMongoRepository(BaseRepository):
    _model = OrderHistory

    async def create(self, order_history: UndersupplyActualServiceLevelItem) -> Optional[OrderHistory]:
        """
        Получить магазин по guid
        """
        return await engine.find_one(self._model, self._model.item == order_history.item)
