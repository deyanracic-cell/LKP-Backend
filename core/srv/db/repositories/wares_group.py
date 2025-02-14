from typing import Optional

from core.api.apps.wares.models import WaresGroup
from core.srv.db.mongodb import engine
from core.srv.db.repositories.core.base import BaseRepository


class WaresGroupMongoRepository(BaseRepository):
    _model = WaresGroup

    async def save(self, wares_group: WaresGroup) -> WaresGroup:
        """
        Сохранить или обновить WaresGroup в MongoDB.
        """
        existing_group = await engine.find_one(WaresGroup, WaresGroup.segment_id == wares_group.segment_id)

        if existing_group:
            existing_group.segment_id = wares_group.segment_id
            existing_group.name = wares_group.name
            existing_group.number = wares_group.number
            existing_group.code = wares_group.code
            existing_group.deferral = wares_group.deferral
            existing_group.groupcode = wares_group.groupcode

            return await engine.save(existing_group)

        else:
            return await engine.save(wares_group)

    async def get_by_segment_or_groupcode(self, segment_number: str, group_code: str = None) -> Optional[WaresGroup]:
        """
        Получить WaresGroup по номеру сегмента. Если не найдено - искать по groupcode.
        """
        if segment_number:
            wares_group = await engine.find_one(WaresGroup, WaresGroup.number == segment_number)
            if wares_group:
                return wares_group

        if group_code:
            wares_group = await engine.find_one(WaresGroup, WaresGroup.groupcode == group_code)
            return wares_group
