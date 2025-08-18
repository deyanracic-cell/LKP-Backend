from typing import List

from core.api.apps.merchandising.schemas.schedule.data import MerchandisersScheduleData, MerchandisersScheduleShortData
from core.base.schemas.responses import SuccessResponseData


class SchedulesListSuccessResponseData(SuccessResponseData):
    data: List[MerchandisersScheduleShortData]
    total: int

class ScheduleSuccessResponseData(SuccessResponseData):
    data: MerchandisersScheduleData

class ScheduleCreateSuccessResponseData(SuccessResponseData):
    data: str

