from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Body, Depends, Path

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.containers import OutsourcingContainer
from core.api.apps.outsourcing.exceptions import OutsourcingException
from core.api.apps.outsourcing.schemas.body import OutsourcingSheetCompletedReportBody
from core.api.apps.outsourcing.schemas.responses import OutsourcingSheetCompletedReportSuccessResponseData
from core.api.apps.outsourcing.services.v1.services import SheetCompletedReportService
from core.base.schemas.responses import ErrorResponseData
from core.srv.dependencies import get_user

v1_0 = APIRouter()


@v1_0.post("/report/sheet_completed", responses={
    200: {"model": OutsourcingSheetCompletedReportSuccessResponseData, "description":
        "Получает данные отчета 'Лист учета оказанных услуг'"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def get_sheet_completed(body: OutsourcingSheetCompletedReportBody = Body(...),
                              user: User = Depends(get_user),

                              service: SheetCompletedReportService = Depends(
                                  Provide[OutsourcingContainer.report_service])):
    """
    Получает данные отчёта 'Лист учета оказанных услуг'
    """
    try:
        data = await service.report(supplier_id=body.supplier_id,
                                    date_from=body.date_from,
                                    date_to=body.date_to,
                                    separate=body.separate,
                                    employees=body.employees,
                                    type_works=body.type_works,
                                    stores=body.stores)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return OutsourcingSheetCompletedReportSuccessResponseData(data=data)
