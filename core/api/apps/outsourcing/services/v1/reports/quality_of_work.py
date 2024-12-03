import dataclasses
from datetime import datetime
from typing import List

from core.api.apps.outsourcing import utils
from core.api.apps.outsourcing.schemas.body import OutsourcingQualityReportBody
from core.api.apps.outsourcing.schemas.data import OutsourcingQualityReportData
from core.api.apps.outsourcing.services.v1.services import PlanFactDivergenceReportService
from core.srv.config import LKP_1C_URL
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


@dataclasses.dataclass
class QualityOfWorkReportServiceImpl(PlanFactDivergenceReportService):
    _client1C: AbstractClient1c

    async def report(self, supplier_id: str,
                     date_from: datetime,
                     date_to: datetime,
                     stores: List[str],
                     type_works: List[str],
                     cities: List[str],
                     directions: List[str]):
        url = f'{LKP_1C_URL}outsourcing/report/quality/'
        body = OutsourcingQualityReportBody(
            dateFrom=date_from,
            dateTo=date_to,
            stores=stores,
            typeWorks=type_works,
            cities=cities,
            directions=directions,
        )

        content = await self._client1C.post(url, body.model_dump(mode='json', by_alias=True))
        utils.validate(content)
        data = OutsourcingQualityReportData.model_validate(content.get('data'))

        return data
