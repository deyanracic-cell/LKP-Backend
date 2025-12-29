from datetime import datetime

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Path, Request
from starlette.exceptions import HTTPException

from core.api.apps.auth.models import User
from core.api.apps.banners.containers import BannersContainer, ReportContainer
from core.api.apps.banners.exceptions import BannersException, ReportException
from core.api.apps.banners.schemas.data import TradeTurnoverData
from core.api.apps.banners.schemas.responses import (
    BannersSuccessResponseData,
    BannerSuccessResponseData,
)
from core.api.apps.banners.service_v1 import BannersService, ReportService
from core.base.schemas.responses import ErrorResponseData
from core.srv.dependencies import get_user

v1_0 = APIRouter()


@v1_0.get(
    "",
    responses={
        200: {"model": BannersSuccessResponseData, "description": "Success found banners"},
        400: {"model": ErrorResponseData, "description": "Found banners error"},
    },
)
@inject
async def api_banners(
    request: Request,
    service: BannersService = Depends(Provide[BannersContainer.banners_service]),
    user: User = Depends(get_user),
):
    try:
        data = await service.get_banners(user)
    except BannersException as e:
        return ErrorResponseData(messages=e.args)

    return BannersSuccessResponseData(data=data)


@v1_0.get(
    "/{id}",
    responses={
        200: {"model": BannerSuccessResponseData, "description": "Success found banner"},
        400: {"model": ErrorResponseData, "description": "Found banner error"},
    },
)
@inject
async def api_banner(
    id: str = Path(..., description="ID баннера"),
    service: BannersService = Depends(Provide[BannersContainer.banners_service]),
):
    """
    Получает баннер
    """
    try:
        data = await service.get_banner(id)
    except BannersException as e:
        return ErrorResponseData(messages=e.args)

    return BannerSuccessResponseData(data=data)


@v1_0.get(
    "/trade_turnover/{supplier_id}/{date_start}/{date_end}",
    responses={
        200: {"model": TradeTurnoverData, "description": "Успешное получение отчета"},
        400: {"model": ErrorResponseData, "description": "Ошибка в параметрах запроса"},
    },
)
@inject
async def api_get_trade_turnover_report(
    supplier_id: str = Path(..., description="Код поставщика"),
    date_start: str = Path(..., description="Дата начала в формате YYYY-MM-DD"),
    date_end: str = Path(..., description="Дата окончания в формате YYYY-MM-DD"),
    service: ReportService = Depends(Provide[ReportContainer.report_service]),
):
    """
    Получает отчет о товарообороте
    """
    try:
        datetime.strptime(date_start, "%Y-%m-%d")
        datetime.strptime(date_end, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Неверный формат даты. Используйте YYYY-MM-DD")

    try:
        data = await service.get_trade_turnover_report(supplier_id, date_start, date_end)
    except ReportException as e:
        return ErrorResponseData(messages=e.args)

    return TradeTurnoverData(data=data)
