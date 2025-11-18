from typing import List

from core.api.apps.merchandising.schemas.schedule.data import (
    MerchandisersScheduleData,
    MerchandisersScheduleShortData,
    TemplateFullInfoData,
    TemplateResponse,
    TemplateWorkScheduleCreateItem,
    TemplateWorkScheduleItem,
)
from core.base.schemas.responses import SuccessResponseData


class SchedulesListSuccessResponseData(SuccessResponseData):
    data: List[MerchandisersScheduleShortData]
    total: int


class ScheduleSuccessResponseData(SuccessResponseData):
    data: MerchandisersScheduleData


class ScheduleCreateSuccessResponseData(SuccessResponseData):
    data: str


class TemplateDetailResponse(SuccessResponseData):
    workSchedule: List[TemplateWorkScheduleItem]


class TemplatesListSuccessResponseData(SuccessResponseData):
    data: List[TemplateResponse]


class TemplateSuccessResponseData(SuccessResponseData):
    data: TemplateDetailResponse


class TemplateCreateSuccessResponseData(SuccessResponseData):
    data: TemplateWorkScheduleCreateItem


class TemplateRegisterSuccessResponseData(SuccessResponseData):
    data: str


class TemplateSuccessFullInfoResponseData(SuccessResponseData):
    data: TemplateFullInfoData
