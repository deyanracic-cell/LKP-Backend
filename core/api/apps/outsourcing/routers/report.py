from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Body, Depends

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.containers import OutsourcingContainer
from core.api.apps.outsourcing.exceptions import OutsourcingException
from core.api.apps.outsourcing.schemas.body import OutsourcingSheetCompletedReportBody, \
    OutsourcingPlanFactDivergenceReportBody, OutsourcingQualityReportBody
from core.api.apps.outsourcing.schemas.responses import OutsourcingSheetCompletedReportSuccessResponseData, \
    OutsourcingPlanFactReportSuccessResponseData, OutsourcingQualityReportSuccessResponseData
from core.api.apps.outsourcing.services.v1.services import SheetCompletedReportService, PlanFactDivergenceReportService, \
    QualityOfWorkReportService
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
                                  Provide[OutsourcingContainer.sheet_completed_report])):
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


@v1_0.post("/report/plan_fact_divergence", responses={
    200: {"model": OutsourcingPlanFactReportSuccessResponseData, "description":
        "Получает данные отчета 'Отчет расхождение план-факт'"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def get_sheet_completed(body: OutsourcingPlanFactDivergenceReportBody = Body(...),
                              user: User = Depends(get_user),

                              service: PlanFactDivergenceReportService = Depends(
                                  Provide[OutsourcingContainer.plan_fact_divergence_report])):
    """
    Получает данные отчёта 'Отчет расхождение план-факт'
    """
    try:
        data = await service.report(supplier_id=body.supplier_id,
                                    date_from=body.date_from,
                                    date_to=body.date_to,
                                    stores=body.stores,
                                    type_works=body.type_works,
                                    cities=body.cities,
                                    directions=body.directions)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return OutsourcingPlanFactReportSuccessResponseData(data=data)


@v1_0.post("/report/quality", responses={
    200: {"model": OutsourcingQualityReportSuccessResponseData, "description":
        "Получаем данные отчета 'Оценка качества работ'"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def get_quality_of_work(body: OutsourcingQualityReportBody = Body(...),
                              service: QualityOfWorkReportService = Depends(
                                  Provide[OutsourcingContainer.quality_of_work_report])):
    """
    Получает данные отчета 'Оценка качества работ'
    """
    try:
        data = await service.report(supplier_id=body.supplier_id,
                                    date_from=body.date_from,
                                    date_to=body.date_to,
                                    stores=body.stores,
                                    type_works=body.type_works,
                                    employees=body.employees, )
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return OutsourcingQualityReportSuccessResponseData(data=data)
