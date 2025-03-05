from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends

from core.api.apps.reports.containers import ReportContainer
from core.api.apps.reports.exceptions import ReportException
from core.api.apps.reports.schemas.data import TradeTurnoverData
from core.api.apps.reports.service_v1 import ReportService
from core.base.schemas.responses import ErrorResponseData

v1_0 = APIRouter()


@v1_0.get(
    "/trade_turnover",
    responses={
        200: {"model": TradeTurnoverData, "description": "Success found user"},
        400: {"model": ErrorResponseData, "description": "Found user error"},
    },
)
@inject
async def api_get_supplier_info_by_name(
    service: ReportService = Depends(Provide[ReportContainer.report_service]),
):
    """
    Получает инфо компании по тексту
    """
    try:
        data = await service.get_trade_turnover_report()
    except ReportException as e:
        return ErrorResponseData(messages=e.args)

    return TradeTurnoverData(data=data)
