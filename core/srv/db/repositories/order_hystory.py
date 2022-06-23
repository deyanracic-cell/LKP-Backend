from typing import Optional

from core.api.apps.undersupply.models import OrderHistory
from core.srv.db.mongodb import engine
from core.srv.db.repositories.core.base import BaseRepository


class StoreMongoRepository(BaseRepository):
    _model = OrderHistory

    async def set_order_history(self, guid: str) -> Optional[OrderHistory]:
        """
        Получить магазин по guid
        """
        return await engine.find_one(self._model, self._model.guid == guid)
