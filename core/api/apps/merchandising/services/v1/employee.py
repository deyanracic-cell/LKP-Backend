import dataclasses
import logging
from typing import Dict, List
from uuid import UUID

from starlette.responses import JSONResponse

from core.api.apps.auth.models import User
from core.api.apps.merchandising.exceptions import ExternalServiceException
from core.api.apps.merchandising.schemas.employee.body import MerchandiserCreate, MerchandiserUpdate
from core.api.apps.merchandising.schemas.employee.data import (
    MerchandiserData,
    MerchandiserPhotoData,
    MerchandiserShortData,
)
from core.api.apps.merchandising.services.v1.services import MerchandiserService
from core.api.apps.outsourcing import utils
from core.srv.api.decorators import update_user_guid_before_call
from core.srv.config import LKP_1C_URL
from core.srv.func.customer_helpers import get_user_customer_codes
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult

logger = logging.getLogger(__name__)


@dataclasses.dataclass
class MerchandiserServiceImpl(MerchandiserService):
    _client1c: AbstractClient1c
    _base_url: str

    @update_user_guid_before_call
    async def get_merchandisers_list(
        self, start: int, size: int, filters: str, sorts: str, user: User, supplier_id: str
    ) -> (List[MerchandiserShortData], int):
        """Получить список мерчендайзеров с пагинацией"""
        try:
            await self.user_suppliers_validation(user, supplier_id)
            params = {"start": start, "size": size, "filter": filters, "sort": sorts, "supplierId": supplier_id}
            response = await self._client1c.get(f"{LKP_1C_URL}/{self._base_url}", MethodResult.Data, params=params)

            data = [MerchandiserShortData(**item) for item in response.get("data").get("list")]
            total = response.get("data").get("size")

            return data, total
        except Exception as e:
            logger.error(f"Ошибка при получении списка мерчендайзеров: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения списка мерчендайзеров: {str(e)}") from e

    @update_user_guid_before_call
    async def create_merchandiser(self, body: MerchandiserCreate, user: User):
        """Создать нового мерчендайзера"""
        try:
            await self.user_suppliers_validation(user, body.supplier_id)
            data: Dict = keys_to_camelcase(utils.add_user_body(body, user))
            response = await self._client1c.post(f"{LKP_1C_URL}/{self._base_url}", data=data)
            if response["error"] == 0:
                return response.get("data")
            else:
                raise Exception(f"{response['messages']}")
        except Exception as e:
            logger.error(f"Ошибка при создании нового мерчендайзера: {e}, supplier_id={body.supplier_id}")
            raise ExternalServiceException(f"Ошибка создания нового мерчендайзера: {str(e)}") from e

    async def get_merchandiser_details(self, merchandiser_guid: UUID, supplier_id: str, user: User) -> MerchandiserData:
        """Получить данные мерчендайзера"""
        try:
            await self.user_suppliers_validation(user, supplier_id)
            params = {"supplierId": supplier_id}
            response = await self._client1c.get(
                f"{LKP_1C_URL}{self._base_url}{merchandiser_guid}", MethodResult.Data, params
            )
            data = response.get("data")
            data["guid"] = merchandiser_guid

            return data
        except Exception as e:
            logger.error(f"Ошибка при получении данных мерчендайзера: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения данных мерчендайзера: {str(e)}") from e

    @update_user_guid_before_call
    async def update_merchandiser(
        self, merchandiser_guid: UUID, body: MerchandiserUpdate, user: User
    ) -> MerchandiserData:
        """Обновить данные мерчендайзера"""
        try:
            await self.user_suppliers_validation(user, body.supplier_id)
            data: Dict = keys_to_camelcase(body.model_dump(exclude_none=True))
            response = await self._client1c.patch(f"{LKP_1C_URL}{self._base_url}{merchandiser_guid}", data=data)
            data = response.get("data")
            data["guid"] = merchandiser_guid

            return response.get("data")
        except Exception as e:
            logger.error(f"Ошибка при обновлении данных мерчендайзера: {e}, supplier_id={body.supplier_id}")
            raise ExternalServiceException(f"Ошибка обновления данных мерчендайзера: {str(e)}") from e

    async def get_merchandiser_photo(
        self, merchandiser_guid: UUID, supplier_id: str, user: User
    ) -> MerchandiserPhotoData:
        """Получить фото мерчендайзера"""
        try:
            await self.user_suppliers_validation(user, supplier_id)
            params = {"supplierId": supplier_id}
            response = await self._client1c.get(
                f"{LKP_1C_URL}{self._base_url}{merchandiser_guid}/photo", MethodResult.Data, params
            )

            return response if isinstance(response, JSONResponse) else response.get("data")
        except Exception as e:
            logger.error(f"Ошибка при получении фото мерчендайзера: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения фото мерчендайзера: {str(e)}") from e

    @classmethod
    async def user_suppliers_validation(cls, user: User, supplier_id: str) -> None:
        """Проверка доступа пользователя к указанному поставщику."""
        try:
            user_suppliers = await get_user_customer_codes(user)
        except Exception as e:
            logger.error(f"Failed to get customer codes for user {user.login}: {e}")
            user_suppliers = []

        if not user_suppliers:
            raise Exception("У пользователя не выставлены контрагенты")

        if supplier_id not in user_suppliers:
            raise Exception("Указан недоступный контрагент")
