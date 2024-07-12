import dataclasses
from datetime import datetime
from typing import List

from core.api.apps.outsourcing import utils
from core.api.apps.outsourcing.schemas.data import OutsourcingStore, OutsourcingTypeWorks, \
    OutsourcingPlanFactDivergenceReportParams, OutsourcingCity, OutsourcingDirection, \
    OutsourcingPlanFactDivergenceReport
from core.api.apps.outsourcing.services.v1.services import PlanFactDivergenceReportService
from core.srv.config import LKP_1C_URL
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


@dataclasses.dataclass
class PlanFactDivergenceReportServiceImpl(PlanFactDivergenceReportService):
    _client1C: AbstractClient1c

    async def report(self, supplier_id: str,
                     date_from: datetime,
                     date_to: datetime,
                     stores: List[OutsourcingStore],
                     type_works: List[OutsourcingTypeWorks],
                     cities: List[OutsourcingCity],
                     directions: List[OutsourcingDirection]):
        url = f'{LKP_1C_URL}outsourcing/report/hoursdivergence/{supplier_id}'
        body = OutsourcingPlanFactDivergenceReportParams(
            dateFrom=date_from,
            dateTo=date_to,
            stores=stores,
            typeWorks=type_works,
            cities=cities,
            directions=directions,
        )
        params = {
            'dateFrom': datetime.isoformat(date_from),
            'dateTo': datetime.isoformat(date_to)
        }

        content = await self._client1C.post(url, body.model_dump(mode='json', by_alias=True), params=params)
        utils.validate(content)
        data = OutsourcingPlanFactDivergenceReport.model_validate(content.get('data'))
        data.report_header.date_from = date_from
        data.report_header.date_to = date_to

        return data
