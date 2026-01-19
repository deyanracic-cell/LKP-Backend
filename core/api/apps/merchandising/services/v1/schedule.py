import dataclasses
import logging
from typing import List, Tuple
from uuid import UUID

from core.api.apps.auth.models import User
from core.api.apps.merchandising.schemas.schedule.body import ScheduleCreate, ScheduleUpdate
from core.api.apps.merchandising.schemas.schedule.data import (
    MerchandisersScheduleData,
    MerchandisersScheduleShortData,
    TemplateCreate,
    TemplateUpdate,
)
from core.api.apps.outsourcing import utils
from core.srv.api.decorators import update_user_guid_before_call
from core.srv.config import LKP_1C_URL
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult

from ...exceptions import ExternalServiceException
from .employee import MerchandiserServiceImpl

logger = logging.getLogger(__name__)


@dataclasses.dataclass
class MerchandiserScheduleService:
    _client1c: AbstractClient1c
    _base_url: str

    @update_user_guid_before_call
    async def get_schedules_list(
        self, start: int, size: int, filters: str, sorts: str, user: User, supplier_id: str
    ) -> (List[MerchandisersScheduleShortData], int):
        try:
            await MerchandiserServiceImpl.user_suppliers_validation(user, supplier_id)
            params = {"start": start, "size": size, "filter": filters, "sort": sorts, "supplierId": supplier_id}

            self._client1c.update_user_guid(str(user.UUID))
            response = await self._client1c.get(f"{LKP_1C_URL}/{self._base_url}", MethodResult.Data, params=params)

            data = [MerchandisersScheduleShortData.model_validate(item) for item in response.get("data").get("list")]
            total = response.get("data").get("size")

            return data, total
        except Exception as e:
            logger.error(f"Ошибка при получении списка графиков: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения списка графиков: {str(e)}") from e

    @update_user_guid_before_call
    async def get_schedule(self, guid: str, user: User, supplier_id: str) -> MerchandisersScheduleData:
        await MerchandiserServiceImpl.user_suppliers_validation(user, supplier_id)
        params = {"supplierId": supplier_id}
        try:
            response = await self._client1c.get(f"{LKP_1C_URL}{self._base_url}{guid}", MethodResult.Data, params)
            if response["error"] != 0:
                raise Exception(f"При получении графика произошла ошибка: {response['messages']}")
            data = response.get("data")
            return data
        except Exception as e:
            logger.error(f"Ошибка при получении графика: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения графика: {str(e)}") from e

    @update_user_guid_before_call
    async def create_schedule(self, body: ScheduleCreate, user: User) -> str:
        await MerchandiserServiceImpl.user_suppliers_validation(user, body.supplier_id)
        data = keys_to_camelcase(body.model_dump(exclude_none=True))
        try:
            response = await self._client1c.post(f"{LKP_1C_URL}/{self._base_url}", data=data)
            if response["error"] == 0:
                return response["data"]
            else:
                raise Exception(f"При создании графика произошла ошибка: {response['messages']}")
        except Exception as e:
            logger.error(f"Ошибка при создании графика: {e}, supplier_id={body.supplier_id}")
            raise ExternalServiceException(f"Ошибка создания графика: {str(e)}") from e

    @update_user_guid_before_call
    async def update_schedule(self, guid: str, body: ScheduleUpdate, user: User) -> str:
        try:
            await MerchandiserServiceImpl.user_suppliers_validation(user, body.supplier_id)
            data = keys_to_camelcase(utils.add_user_body(body, user))
            response = await self._client1c.patch(f"{LKP_1C_URL}/{self._base_url}{guid}", data=data)
            if response["error"] == 0:
                return response["data"]
            else:
                raise Exception(f"При обновлении графика произошла ошибка: {response['messages']}")
        except Exception as e:
            logger.error(f"Ошибка при обновлении графика: {e}, supplier_id={body.supplier_id}")
            raise ExternalServiceException(f"Ошибка обновления графика: {str(e)}") from e

    @update_user_guid_before_call
    async def get_schedule_templates_list(self, supplier_id: str, user: User) -> Tuple[List[dict], int]:
        await MerchandiserServiceImpl.user_suppliers_validation(user, supplier_id)
        params = {"supplierId": supplier_id}
        try:
            response = await self._client1c.get(
                f"{LKP_1C_URL}/{self._base_url}templates", MethodResult.Data, params=params
            )
            if response["error"] != 0:
                raise Exception(f"При получении списка шаблонов произошла ошибка: {response['messages']}")
            data = response.get("data")
            return data
        except Exception as e:
            logger.error(f"Ошибка при получении списка шаблонов: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения списка шаблонов: {str(e)}") from e

    @update_user_guid_before_call
    async def create_schedule_template(self, body: TemplateCreate, user: User, supplier_id: str) -> dict:
        await MerchandiserServiceImpl.user_suppliers_validation(user, supplier_id)
        data = keys_to_camelcase(body.model_dump(exclude_none=True))
        params = {"supplierId": supplier_id}

        try:
            response = await self._client1c.post(f"{LKP_1C_URL}/{self._base_url}templates", params=params, data=data)

            if response["error"] == 0:
                return response["data"]
            else:
                raise Exception(f"При создании шаблона произошла ошибка: {response['messages']}")
        except Exception as e:
            logger.error(f"Ошибка при создании шаблона: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка создания шаблона: {str(e)}") from e

    @update_user_guid_before_call
    async def get_schedule_template(self, guid: UUID, user: User, supplier_id: str) -> dict:
        await MerchandiserServiceImpl.user_suppliers_validation(user, supplier_id)
        params = {"supplierId": supplier_id}

        try:
            response = await self._client1c.get(
                f"{LKP_1C_URL}/{self._base_url}templates/{guid}", MethodResult.Data, params=params
            )

            if response["error"] != 0:
                raise Exception(f"При получении шаблона произошла ошибка: {response['messages']}")

            return response.get("data", {})
        except Exception as e:
            logger.error(f"Ошибка при получении шаблона: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения шаблона: {str(e)}") from e

    @update_user_guid_before_call
    async def register_schedule_template(self, user: User, body, guid):
        await MerchandiserServiceImpl.user_suppliers_validation(user, body.supplier_id)
        data = keys_to_camelcase(body.model_dump(exclude_none=True))

        try:
            response = await self._client1c.post(f"{LKP_1C_URL}/{self._base_url}{guid}/register", data=data)

            if response["error"] == 0:
                return response["data"]
            else:
                raise Exception(f"При создании шаблона произошла ошибка: {response['messages']}")
        except Exception as e:
            logger.error(f"Ошибка при создании шаблона: {e}, supplier_id={body.supplier_id}")
            raise ExternalServiceException(f"Ошибка создания шаблона: {str(e)}") from e

    @update_user_guid_before_call
    async def update_schedule_template(self, guid: UUID, body: TemplateUpdate, user: User) -> dict:
        await MerchandiserServiceImpl.user_suppliers_validation(user, body.supplier_id)
        data = keys_to_camelcase(body.model_dump(exclude_none=True))

        try:
            response = await self._client1c.patch(f"{LKP_1C_URL}/{self._base_url}templates/{guid}", data=data)

            if response["error"] == 0:
                return response["data"]
            else:
                raise Exception(f"При обновлении шаблона произошла ошибка: {response['messages']}")
        except Exception as e:
            logger.error(f"Ошибка при обновлении шаблона: {e}, supplier_id={body.supplier_id}")
            raise ExternalServiceException(f"Ошибка обновления шаблона: {str(e)}") from e
