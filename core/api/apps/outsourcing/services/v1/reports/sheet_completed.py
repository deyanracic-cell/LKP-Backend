import dataclasses
from datetime import datetime, timedelta, timezone
from typing import List

from core.api.apps.outsourcing import utils
from core.api.apps.outsourcing.schemas.data import (
    OutsourcingEmployees,
    OutsourcingSheetCompletedReport,
    OutsourcingSheetCompletedReportData,
    OutsourcingSheetCompletedReportParams,
    OutsourcingStore,
    OutsourcingTypeWorks,
)
from core.api.apps.outsourcing.services.v1.services import SheetCompletedReportService
from core.srv.config import LKP_1C_URL
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


@dataclasses.dataclass
class SheetCompletedReportServiceImpl(SheetCompletedReportService):
    _client1C: AbstractClient1c

    async def report(
        self,
        supplier_id: str,
        separate: int,
        date_from: datetime,
        date_to: datetime,
        stores: List[OutsourcingStore],
        type_works: List[OutsourcingTypeWorks],
        employees: List[OutsourcingEmployees],
    ):
        url = f"{LKP_1C_URL}outsourcing/report/sheetcompletedservice/{supplier_id}/"
        params = OutsourcingSheetCompletedReportParams(
            separate=separate,
            dateFrom=date_from,
            dateTo=date_to,
            stores=stores,
            typeWorks=type_works,
            employees=employees,
        )
        content = await self._client1C.post(url, params.model_dump(mode="json", by_alias=True))
        utils.validate(content)
        reports = [OutsourcingSheetCompletedReport.model_validate(data) for data in content.get("data")]

        return OutsourcingSheetCompletedReportData(dateFrom=date_from, dateTo=date_to, reports=reports)

    def convert_to_timezone_plus_10(self, dt: datetime) -> datetime:
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        tz_plus_10 = timezone(timedelta(hours=10))
        return dt.astimezone(tz_plus_10)
