import dataclasses
from typing import List
from uuid import UUID

from core.api.apps.auth.models import User
from core.api.apps.merchandising.schemas.data import MerchandiserData, MerchandiserFotoData, MerchandiserShortData
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


@dataclasses.dataclass
class MerchandiserServiceImpl:
    _client1c: AbstractClient1c
    _base_url: str = "merchandising/merchandisers/"

    async def get_merchandisers_list(
        self, start: int, size: int, filters: str, sorts: str
    ) -> (List[MerchandiserShortData], int):
        """Получить список мерчендайзеров с пагинацией"""
        params = {"start": start, "size": size, "filter": filters, "sort": sorts}

        response = await self._client1c.get(self._base_url, MethodResult.Data, params=params)

        data = [MerchandiserShortData(**item) for item in response.get("data", [])]
        total = response.get("total", 0)

        return data, total

    async def create_merchandiser(self, body: dict, user: User) -> MerchandiserData:
        """Создать нового мерчендайзера"""
        body["userUuid"] = user.UUID
        body["userLogin"] = user.login

        response = await self._client1c.post(self._base_url, data=body)

        return MerchandiserData(**response["data"])

    async def get_merchandiser_details(self, merchandiser_guid: UUID) -> MerchandiserData:
        """Получить данные мерчендайзера"""
        response = await self._client1c.get(f"{self._base_url}{merchandiser_guid}")

        return MerchandiserData(**response["data"])

    async def update_merchandiser(self, merchandiser_guid: UUID, body: dict, user: User) -> MerchandiserData:
        """Обновить данные мерчендайзера"""
        body["userUuid"] = user.UUID
        body["userLogin"] = user.login

        response = await self._client1c.patch(f"{self._base_url}{merchandiser_guid}", data=body)

        return MerchandiserData(**response["data"])

    async def get_merchandiser_photo(self, merchandiser_guid: UUID) -> MerchandiserFotoData:
        """Получить фото мерчендайзера"""
        response = await self._client1c.get(f"{self._base_url}{merchandiser_guid}/foto")

        return MerchandiserFotoData(**response["data"])

    async def deactivate_merchandiser(self, merchandiser_guid: UUID, user: User) -> None:
        """Деактивировать мерчендайзера"""
        params = {"userUuid": user.UUID, "userLogin": user.login}

        await self._client1c.delete(f"{self._base_url}{merchandiser_guid}", params=params)
