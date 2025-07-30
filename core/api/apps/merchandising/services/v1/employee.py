import dataclasses
from typing import Dict, List
from uuid import UUID

from core.api.apps.auth.models import User
from core.api.apps.merchandising.schemas.employee.data import MerchandiserData, MerchandiserFotoData, \
    MerchandiserShortData
from core.api.apps.merchandising.services.v1.services import MerchandiserService
from core.api.apps.outsourcing import utils
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


@dataclasses.dataclass
class MerchandiserServiceImpl(MerchandiserService):
    _client1c: AbstractClient1c
    _base_url: str
    # Для теста сервиса которого нет на тесте 1с
    LKP_1C_URL: str = "http://rn-smk-dev.sweetland.local/test_LKP_olkhov/hs/api"

    async def get_merchandisers_list(
            self, start: int, size: int, filters: str, sorts: str, user: User
    ) -> (List[MerchandiserShortData], int):
        """Получить список мерчендайзеров с пагинацией"""
        params = {"start": start, "size": size, "filter": filters, "sort": sorts}

        self._client1c.update_user_guid(str(user.UUID))
        response = await self._client1c.get(f"{self.LKP_1C_URL}/{self._base_url}", MethodResult.Data, params=params)

        data = [MerchandiserShortData(**item) for item in response.get("data").get("list")]
        total = response.get("data").get("size")

        return data, total

    async def create_merchandiser(self, body: dict, user: User):
        """Создать нового мерчендайзера"""

        self._client1c.update_user_guid(str(user.UUID))
        data: Dict = keys_to_camelcase(utils.add_user_body(body, user))
        response = await self._client1c.post(f"{self.LKP_1C_URL}/{self._base_url}", data=data)
        if response["error"] == 0:
            return "Сотрудник мерчендайзинга успешно создан"
        else:
            raise Exception(f"При создании сотрудника произошла ошибка: {response['messages']}")

    async def get_merchandiser_details(self, merchandiser_guid: UUID) -> MerchandiserData:
        """Получить данные мерчендайзера"""
        response = await self._client1c.get(f"{self.LKP_1C_URL}{self._base_url}{merchandiser_guid}", MethodResult.Data)
        data = response.get("data")
        data["guid"] = merchandiser_guid

        return data

    async def update_merchandiser(self, merchandiser_guid: UUID, body: dict, user: User) -> MerchandiserData:
        """Обновить данные мерчендайзера"""
        self._client1c.update_user_guid(str(user.UUID))
        data: Dict = keys_to_camelcase(utils.add_user_body(body, user))
        response = await self._client1c.patch(f"{self.LKP_1C_URL}{self._base_url}{merchandiser_guid}", data=data)
        data = response.get("data")
        data["guid"] = merchandiser_guid

        return response.get("data")

    async def get_merchandiser_photo(self, merchandiser_guid: UUID) -> MerchandiserFotoData:
        """Получить фото мерчендайзера"""
        response = await self._client1c.get(
            f"{self.LKP_1C_URL}{self._base_url}{merchandiser_guid}/foto", MethodResult.Data
        )

        return response.get("data")

    async def deactivate_merchandiser(self, merchandiser_guid: UUID, user: User) -> None:
        """Деактивировать мерчендайзера"""
        params = {"userUuid": user.UUID, "userLogin": user.login}

        await self._client1c.delete(f"{self._base_url}{merchandiser_guid}", params=params)
