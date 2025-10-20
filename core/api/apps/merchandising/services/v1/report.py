import dataclasses
from starlette.exceptions import HTTPException
from typing import List
from .employee import MerchandiserServiceImpl

from core.api.apps.auth.models import User
from core.srv.api.decorators import update_user_guid_before_call
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult
from ...schemas.report.body import ProductivityReportItem, ScheduleReportItem


@dataclasses.dataclass
class MerchandisingReportService:
    _client1c: AbstractClient1c
    _base_url: str
    # Для теста сервиса которого нет на тесте 1с
    LKP_1C_URL: str = "http://rn-smk-dev.sweetland.local/test_LKP_olkhov/hs/api"


    @update_user_guid_before_call
    async def get_productivity_report(
            self,
            start_date: str,
            end_date: str,
            merchandiser: str,
            store: str,
            supplier_id: str,
            user: User
    ) -> List[ProductivityReportItem]:
        """Получить отчет по продуктивности"""
        MerchandiserServiceImpl.user_suppliers_validation(user, supplier_id)
        params = {
            "startDate": start_date,
            "endDate": end_date,
            "merchandiser": merchandiser,
            "store": store,
            "supplierId": supplier_id
        }
        try:
            response = await self._client1c.get(
                f"{self.LKP_1C_URL}/report/productivity",
                MethodResult.Data,
                params=params
            )
            if response["error"] != 0:
                raise Exception(f"При получении отчета произошла ошибка: {response['messages']}")
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Ошибка сервера: {str(e)}"
            )
        data = response.get("data", [])
        return [ProductivityReportItem(**item) for item in data]

    @update_user_guid_before_call
    async def get_schedule_report(
            self,
            start_date: str,
            end_date: str,
            merchandiser: str,
            store: str,
            supplier_id: str,
            user: User
    ) -> List[ScheduleReportItem]:
        """Получить график работы мерчендайзеров"""
        MerchandiserServiceImpl.user_suppliers_validation(user, supplier_id)

        params = {
            "startDate": start_date,
            "endDate": end_date,
            "merchandiser": merchandiser,
            "store": store,
            "supplierId": supplier_id
        }
        try:
            response = await self._client1c.get(
                f"{self.LKP_1C_URL}/report/schedules",
                MethodResult.Data,
                params=params
            )
            if response["error"] != 0:
                raise Exception(f"При получении отчета произошла ошибка: {response['messages']}")
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Ошибка сервера: {str(e)}"
            )
        data = response.get("data", [])
        return [ScheduleReportItem(**item) for item in data]