import abc
from typing import List
from uuid import UUID

from core.api.apps.auth.models import User
from core.api.apps.merchandising.schemas.employee.body import MerchandiserCreate, MerchandiserUpdate
from core.api.apps.merchandising.schemas.employee.data import MerchandiserData, MerchandiserFotoData, \
    MerchandiserShortData


class MerchandiserService(abc.ABC):
    @abc.abstractmethod
    async def get_merchandisers_list(
            self, start: int, size: int, filters: str, sorts: str, user: User
    ) -> (List[MerchandiserShortData], int):
        """Получить список мерчендайзеров с пагинацией"""

    @abc.abstractmethod
    async def create_merchandiser(self, body: MerchandiserCreate, user: User):
        """Создать нового мерчендайзера"""

    @abc.abstractmethod
    async def get_merchandiser_details(self, merchandiser_guid: UUID) -> MerchandiserData:
        """Получить данные мерчендайзера"""

    @abc.abstractmethod
    async def update_merchandiser(
            self, merchandiser_guid: UUID, body: MerchandiserUpdate, user: User
    ) -> MerchandiserData:
        """Обновить данные мерчендайзера"""

    @abc.abstractmethod
    async def get_merchandiser_photo(self, merchandiser_guid: UUID) -> MerchandiserFotoData:
        """Получить фото мерчендайзера"""

    @abc.abstractmethod
    async def deactivate_merchandiser(self, merchandiser_guid: UUID, user: User) -> None:
        """Деактивировать мерчендайзера"""
