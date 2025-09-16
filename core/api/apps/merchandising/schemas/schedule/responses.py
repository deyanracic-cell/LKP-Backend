from typing import List

from core.api.apps.merchandising.schemas.schedule.data import MerchandisersScheduleData, MerchandisersScheduleShortData, \
    TemplateWorkScheduleItem, TemplateResponse
from core.base.schemas.responses import SuccessResponseData


class SchedulesListSuccessResponseData(SuccessResponseData):
    data: List[MerchandisersScheduleShortData]
    total: int

class ScheduleSuccessResponseData(SuccessResponseData):
    data: MerchandisersScheduleData

class ScheduleCreateSuccessResponseData(SuccessResponseData):
    data: str

class TemplateDetailResponse(SuccessResponseData):
    guid: str
    workSchedule: List[TemplateWorkScheduleItem]

class TemplatesListSuccessResponseData(SuccessResponseData):
    data: List[TemplateResponse]

class TemplateSuccessResponseData(SuccessResponseData):
    data: TemplateDetailResponse

