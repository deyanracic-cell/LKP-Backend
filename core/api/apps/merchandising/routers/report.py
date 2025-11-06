import logging

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends
from fastapi.params import Query

from core.api.apps.auth.models import User
from core.api.apps.merchandising.containers import MerchandisingContainer
from core.api.apps.merchandising.schemas.report.responses import (
    DeactivationReportResponseData,
    ProductivityReportResponseData,
    ScheduleReportResponseData,
)
from core.api.apps.merchandising.services.v1.report import MerchandisingReportService
from core.base.schemas.responses import ErrorResponseData
from core.srv.dependencies import get_user

logger = logging.getLogger(__name__)

v1_0 = APIRouter()
v1_0_no_protection = APIRouter()


@v1_0.get(
    "/report/productivity",
    responses={
        200: {"model": ProductivityReportResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def get_productivity_report(
    start_date: str = Query(..., alias="startDate", description="Дата начала в формате ISO"),
    end_date: str = Query(..., alias="endDate", description="Дата окончания в формате ISO"),
    merchandiser: str = Query([], description="Массив GUID мерчендайзеров"),
    store: str = Query([], description="Массив GUID магазинов"),
    supplier_id: str = Query(..., alias="supplierId", description="GUID контрагента"),
    service: MerchandisingReportService = Depends(Provide[MerchandisingContainer.merchandisers_report_service]),
    user: User = Depends(get_user),
):
    """
    Получить отчет по продуктивности мерчендайзеров
    """
    try:
        logger.info("Попытка получения отчета по продуктивности мерчендайзеров по: %s", supplier_id)

        data = await service.get_productivity_report(
            start_date=start_date,
            end_date=end_date,
            merchandiser=str(merchandiser),
            store=str(store),
            supplier_id=supplier_id,
            user=user,
        )

        logger.info("Ответ от 1С: %s ", data)
    except Exception as e:
        return ErrorResponseData(messages=[str(e)])

    return ProductivityReportResponseData(data=data)


@v1_0.get(
    "/report/schedules",
    responses={
        200: {"model": ScheduleReportResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def get_schedule_report(
    start_date: str = Query(..., alias="startDate", description="Дата начала в формате ISO"),
    end_date: str = Query(..., alias="endDate", description="Дата окончания в формате ISO"),
    merchandiser: str = Query("[]", description="Массив GUID мерчендайзеров"),
    store: str = Query("[]", description="Массив GUID магазинов"),
    supplier_id: str = Query(..., alias="supplierId", description="GUID контрагента"),
    service: MerchandisingReportService = Depends(Provide[MerchandisingContainer.merchandisers_report_service]),
    user: User = Depends(get_user),
):
    """
    Получить график работы мерчендайзеров
    """
    try:
        logger.info("Попытка получения график работы мерчендайзеров по: %s", supplier_id)

        data = await service.get_schedule_report(
            start_date=start_date,
            end_date=end_date,
            merchandiser=str(merchandiser),
            store=str(store),
            supplier_id=supplier_id,
            user=user,
        )

        logger.info("Ответ от 1С: %s ", data)
    except Exception as e:
        return ErrorResponseData(messages=[str(e)])

    return ScheduleReportResponseData(data=data)


@v1_0.get(
    "/report/deactivation",
    responses={
        200: {"model": ProductivityReportResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def get_deactivation_report(
    start_date: str = Query(..., alias="startDate", description="Дата начала в формате ISO"),
    end_date: str = Query(..., alias="endDate", description="Дата окончания в формате ISO"),
    reason_for_deactivation: str = Query([], alias="reasonForDeactivation", description="Причина деактивации"),
    supplier_id: str = Query(..., alias="supplierId", description="GUID контрагента"),
    service: MerchandisingReportService = Depends(Provide[MerchandisingContainer.merchandisers_report_service]),
    user: User = Depends(get_user),
):
    """
    Получить отчет по деактивации мерчендайзеров
    """
    try:
        logger.info("Попытка получения отчета по продуктивности мерчендайзеров по: %s", supplier_id)

        data = await service.get_deactivation_report(
            start_date=start_date,
            end_date=end_date,
            reason_for_deactivation=str(reason_for_deactivation) if reason_for_deactivation else "[]",
            supplier_id=supplier_id,
            user=user,
        )

        logger.info("Ответ от 1С: %s ", data)
    except Exception as e:
        return ErrorResponseData(messages=[str(e)])

    return DeactivationReportResponseData(data=data)
