import dataclasses
import logging
from typing import List

from core.api.apps.auth.models import User
from core.srv.api.decorators import update_user_guid_before_call
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult

from ...exceptions import ExternalServiceException
from ...schemas.report.body import DeactivationReportItem, ScheduleReportItem, StoreData
from .employee import MerchandiserServiceImpl

logger = logging.getLogger(__name__)


@dataclasses.dataclass
class MerchandisingReportService:
    _client1c: AbstractClient1c
    _base_url: str
    # Для теста сервиса которого нет на тесте 1с
    LKP_1C_URL: str = "http://rn-smk-dev.sweetland.local/test_LKP_olkhov/hs/api"

    @update_user_guid_before_call
    async def get_productivity_report(
        self, start_date: str, end_date: str, merchandiser: str, store: str, supplier_id: str, user: User
    ) -> List[StoreData]:
        """Получить отчет по продуктивности"""
        MerchandiserServiceImpl.user_suppliers_validation(user, supplier_id)
        params = {
            "startDate": start_date,
            "endDate": end_date,
            "merchandiser": merchandiser,
            "store": store,
            "supplierId": supplier_id,
        }
        try:
            response = await self._client1c.get(
                f"{self.LKP_1C_URL}/merchandising/report/productivity", MethodResult.Data, params=params
            )
            if response["error"] != 0:
                raise Exception(f"При получении отчета произошла ошибка: {response['messages']}")
            data = response.get("data", [])
            return [StoreData(**item) for item in data]
        except Exception as e:
            logger.error(f"Ошибка при получении отчета по продуктивности: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения отчета по продуктивности: {str(e)}") from e

    @update_user_guid_before_call
    async def get_schedule_report(
        self, start_date: str, end_date: str, merchandiser: str, store: str, supplier_id: str, user: User
    ) -> List[ScheduleReportItem]:
        """Получить график работы мерчендайзеров"""
        MerchandiserServiceImpl.user_suppliers_validation(user, supplier_id)

        params = {
            "startDate": start_date,
            "endDate": end_date,
            "merchandiser": merchandiser,
            "store": store,
            "supplierId": supplier_id,
        }
        try:
            response = await self._client1c.get(
                f"{self.LKP_1C_URL}/merchandising/report/schedules", MethodResult.Data, params=params
            )
            if response["error"] != 0:
                raise Exception(f"При получении отчета произошла ошибка: {response['messages']}")
            data = response.get("data", [])
            return [ScheduleReportItem(**item) for item in data]
        except Exception as e:
            logger.error(f"Ошибка при получении графика работы мерчендайзеров: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения графика работы мерчендайзеров: {str(e)}") from e

    @update_user_guid_before_call
    async def get_deactivation_report(
        self, start_date: str, end_date: str, reason_for_deactivation: str, supplier_id: str, user: User
    ) -> List[DeactivationReportItem]:
        """Получить отчет по деактивации мерчендайзеров"""
        MerchandiserServiceImpl.user_suppliers_validation(user, supplier_id)
        params = {
            "startDate": start_date,
            "endDate": end_date,
            "reasonForDeactivation": reason_for_deactivation,
            "supplierId": supplier_id,
        }
        try:
            response = await self._client1c.get(
                f"{self.LKP_1C_URL}/merchandising/report/deactivation", MethodResult.Data, params=params
            )
            if response["error"] != 0:
                raise Exception(f"При получении отчета произошла ошибка: {response['messages']}")
            data = response.get("data", [])
            return [DeactivationReportItem(**item) for item in data]
        except Exception as e:
            logger.error(f"Ошибка при получении отчета по продуктивности: {e}, supplier_id={supplier_id}")
            raise ExternalServiceException(f"Ошибка получения отчета по продуктивности: {str(e)}") from e
