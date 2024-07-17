import dataclasses
from datetime import datetime
from decimal import Decimal
from typing import List, Dict

from core.api.apps.outsourcing import utils
from core.api.apps.outsourcing.schemas.data import OutsourcingStore, OutsourcingTypeWorks, \
    OutsourcingPlanFactDivergenceReportParams, OutsourcingCity, OutsourcingDirection, \
    OutsourcingPlanFactDivergenceReport, OutsourcingPlanFactDivergenceDayReportData
from core.api.apps.outsourcing.services.v1.services import PlanFactDivergenceReportService
from core.srv.config import LKP_1C_URL
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


@dataclasses.dataclass
class DayValue:
    employee_plan: Decimal = Decimal('0')
    employee_fact: Decimal = Decimal('0')
    hours_plan: Decimal = Decimal('0')
    hours_fact: Decimal = Decimal('0')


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

        total_days = self._calc_total_days(data)
        for day in total_days:
            day_value = total_days[day]
            data.report_header.total_days.append(
                OutsourcingPlanFactDivergenceDayReportData(
                    date=day,
                    employeePlan=day_value.employee_plan,
                    employeeFact=day_value.employee_fact,
                    hoursPlan=day_value.hours_plan,
                    hoursFact=day_value.hours_fact
                ))
        return data

    @staticmethod
    def _get_day_value(day: OutsourcingPlanFactDivergenceDayReportData,
                       values: Dict[datetime, DayValue]) -> DayValue:
        if (v := values.get(day.date)) is None:
            v = DayValue()
        v.employee_plan += Decimal(str(day.employee_plan))
        v.employee_fact += Decimal(str(day.employee_fact))
        v.hours_plan += Decimal(str(day.hours_plan))
        v.hours_fact += Decimal(str(day.hours_fact))

        return v

    def _calc_total_days(self, data: OutsourcingPlanFactDivergenceReport) -> Dict[datetime, DayValue]:
        values = {}
        for row in data.rows:
            for day in row.days:
                values[day.date] = self._get_day_value(
                    day,
                    values)
        return values
