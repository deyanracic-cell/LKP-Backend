import dataclasses
from typing import Dict, List
from uuid import UUID

from starlette.responses import JSONResponse

from core.api.apps.auth.models import User
from core.api.apps.merchandising.schemas.employee.body import MerchandiserUpdate, MerchandiserCreate
from core.api.apps.merchandising.schemas.employee.data import (
    MerchandiserData,
    MerchandiserPhotoData,
    MerchandiserShortData,
)
from core.api.apps.merchandising.services.v1.services import MerchandiserService
from core.api.apps.outsourcing import utils
from core.srv.api.decorators import update_user_guid_before_call
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


@dataclasses.dataclass
class MerchandiserServiceImpl(MerchandiserService):
    _client1c: AbstractClient1c
    _base_url: str
    # Для теста сервиса которого нет на тесте 1с
    LKP_1C_URL: str = "http://rn-smk-dev.sweetland.local/test_LKP_olkhov/hs/api"

    @update_user_guid_before_call
    async def get_merchandisers_list(
        self, start: int, size: int, filters: str, sorts: str, user: User, supplier_id: str
    ) -> (List[MerchandiserShortData], int):
        """Получить список мерчендайзеров с пагинацией"""
        self.user_suppliers_validation(user, supplier_id)
        params = {"start": start, "size": size, "filter": filters, "sort": sorts, "supplierId": supplier_id}
        response = await self._client1c.get(f"{self.LKP_1C_URL}/{self._base_url}", MethodResult.Data, params=params)

        data = [MerchandiserShortData(**item) for item in response.get("data").get("list")]
        total = response.get("data").get("size")

        return data, total

    @update_user_guid_before_call
    async def create_merchandiser(self, body: MerchandiserCreate, user: User):
        """Создать нового мерчендайзера"""
        self.user_suppliers_validation(user, body.supplier_id)
        data: Dict = keys_to_camelcase(utils.add_user_body(body, user))
        response = await self._client1c.post(f"{self.LKP_1C_URL}/{self._base_url}", data=data)
        if response["error"] == 0:
            return response.get("data")
        else:
            raise Exception(f"При создании сотрудника произошла ошибка: {response['messages']}")

    async def get_merchandiser_details(self, merchandiser_guid: UUID, supplier_id: str, user: User) -> MerchandiserData:
        """Получить данные мерчендайзера"""
        self.user_suppliers_validation(user, supplier_id)
        params = {"supplierId": supplier_id}
        response = await self._client1c.get(f"{self.LKP_1C_URL}{self._base_url}{merchandiser_guid}", MethodResult.Data, params)
        data = response.get("data")
        data["guid"] = merchandiser_guid

        return data

    @update_user_guid_before_call
    async def update_merchandiser(
        self, merchandiser_guid: UUID, body: MerchandiserUpdate, user: User
    ) -> MerchandiserData:
        """Обновить данные мерчендайзера"""
        self.user_suppliers_validation(user, body.supplier_id)
        data: Dict = keys_to_camelcase(body.model_dump(exclude_none=True))
        response = await self._client1c.patch(f"{self.LKP_1C_URL}{self._base_url}{merchandiser_guid}", data=data)
        data = response.get("data")
        data["guid"] = merchandiser_guid

        return response.get("data")

    async def get_merchandiser_photo(self, merchandiser_guid: UUID, supplier_id: str, user: User) -> MerchandiserPhotoData:
        """Получить фото мерчендайзера"""
        self.user_suppliers_validation(user, supplier_id)
        params = {"supplierId": supplier_id}
        response = await self._client1c.get(
            f"{self.LKP_1C_URL}{self._base_url}{merchandiser_guid}/photo", MethodResult.Data, params
        )

        return response if isinstance(response, JSONResponse) else response.get("data")

    @classmethod
    def user_suppliers_validation(self, user: User, supplier_id):
        user_suppliers = [supplier["id"] for supplier in user.suppliers]
        if user_suppliers:
            if supplier_id not in user_suppliers:
                raise Exception("Указан недоступный контрагент")
        else:
            raise Exception("У пользователя не выставлены контрагенты")
