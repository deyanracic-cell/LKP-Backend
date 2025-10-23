import logging
from typing import Optional

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends
from fastapi.params import Body, Path

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.containers import OutsourcingContainer
from core.api.apps.outsourcing.exceptions import OutsourcingException
from core.api.apps.outsourcing.schemas.body import (
    OutsourcingApplicationAddDayBody,
    OutsourcingApplicationAddRowBody,
    OutsourcingApplicationCompleteBody,
    OutsourcingApplicationSplitBody,
    OutsourcingApplicationsSearchBody,
)
from core.api.apps.outsourcing.schemas.data import OutsourcingApplicationComplete
from core.api.apps.outsourcing.schemas.responses import (
    ApplicationsSuccessResponseData,
    EmployeesWorkTimeSuccessResponseData,
    EmployeesWorkTypeSuccessResponseData,
    GetOutsourcingStatisticSuccessResponseData,
    OutsourcingApplicationCompleteData,
    OutsourcingApplicationDayEmployeesResponseData,
    OutsourcingApplicationSplitData,
    StatusEmployeeSuccessResponseData,
)
from core.api.apps.outsourcing.services.v1.services import OutsourcingEmployeeService, OutsourcingService
from core.base.schemas.responses import ErrorResponseData
from core.srv.dependencies import get_user

logger = logging.getLogger(__name__)

v1_0 = APIRouter()


@v1_0.get(
    "/statistic/{supplier_id}",
    responses={
        200: {"model": GetOutsourcingStatisticSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
    },
)
@inject
async def api_get_outsourcing_statistic(
    supplier_id: str = Path(..., description="Код поставщика"),
    service: OutsourcingService = Depends(Provide[OutsourcingContainer.outsourcing_service]),
):
    """
    Получает статистику для виджета на главном экране
    """
    try:
        data = await service.get_outsourcing_statistic(supplier_id)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return GetOutsourcingStatisticSuccessResponseData(data=data)


@v1_0.post(
    "/applications/{supplier_id}",
    responses={
        200: {"model": ApplicationsSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_applications(
    supplier_id: str = Path(..., description="Код поставщика"),
    body: OutsourcingApplicationsSearchBody = Body(...),
    service: OutsourcingService = Depends(Provide[OutsourcingContainer.outsourcing_service]),
):
    """
    Получает заявки на аутсорс с фильтрацией и пагинацией
    """
    try:
        start = body.pagination.page_number
        size = body.pagination.page_size

        logger.info("Попытка получения заявки на аутсорс по: %s", supplier_id)

        data = await service.get_applications_with_filters(
            supplier_id=supplier_id,
            date_from=body.date_from,
            date_to=body.date_to,
            filters=body.filter,
            order=body.order,
            start=start,
            size=size,
        )

        logger.info("Ответ от 1С: %s ", data)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationsSuccessResponseData(data=data)


@v1_0.get(
    "/application/employees/{supplier_id}/{date_start}/{date_end}/{store}/{direction}/{type_work}/{guid_task}/{gender}",
    responses={
        200: {"model": OutsourcingApplicationDayEmployeesResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_application_day_employees(
    supplier_id: str = Path(..., description="Код поставщика"),
    date_start: Optional[str] = Path(..., description="Дата начала работ"),
    date_end: Optional[str] = Path(..., description="Дата окончания работ"),
    store: Optional[str] = Path(..., description="Магазин"),
    direction: Optional[str] = Path(..., description="Направление"),
    type_work: Optional[str] = Path(..., description="Вид работы"),
    guid_task: Optional[str] = Path(..., description="Идентификатор заявки"),
    gender: Optional[str] = Path(..., description="Пол сотрудника"),
    service: OutsourcingService = Depends(Provide[OutsourcingContainer.outsourcing_service]),
):
    """
    Получает сотрудников заявки Планирование дня на аутсорс
    """
    try:
        data = await service.get_application_day_employees(
            supplier_id, date_start, date_end, gender, store, type_work, direction, guid_task
        )
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return OutsourcingApplicationDayEmployeesResponseData(data=data)


@v1_0.post(
    "/applications/row/{supplier_id}/{date_from}/{date_to}",
    responses={
        200: {"model": ApplicationsSuccessResponseData, "description": "Ok"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_add_application_row(
    supplier_id: str = Path(..., description="Код поставщика"),
    date_from: Optional[str] = Path(..., description="Период с..."),
    date_to: Optional[str] = Path(..., description="Период по..."),
    body: OutsourcingApplicationAddRowBody = Body(...),
    user: User = Depends(get_user),
    service: OutsourcingService = Depends(Provide[OutsourcingContainer.outsourcing_service]),
):
    """
    Назначает сотрудников по строке
    """
    try:
        await service.add_application_row(supplier_id, body, user)
        data = await service.get_applications(
            supplier_id, date_from, date_to, body.store, body.type_work, body.direction, body.guid_string_task
        )
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)
    return ApplicationsSuccessResponseData(data=data)


@v1_0.post(
    "/applications/day/{supplier_id}/{date_from}/{date_to}",
    responses={
        200: {"model": ApplicationsSuccessResponseData, "description": "Ok"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_add_application_day(
    supplier_id: str = Path(..., description="Код поставщика"),
    date_from: str | None = Path(..., description="Период с..."),
    date_to: str | None = Path(..., description="Период по..."),
    body: OutsourcingApplicationAddDayBody = Body(...),
    user: User = Depends(get_user),
    service: OutsourcingService = Depends(Provide[OutsourcingContainer.outsourcing_service]),
):
    """
    Планирование сотрудников на день
    """
    try:
        await service.add_application_day(supplier_id, body, user)
        data = await service.get_applications(
            supplier_id, date_from, date_to, body.store, body.type_work, body.direction, body.guid_string_task
        )
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)
    return ApplicationsSuccessResponseData(data=data)


@v1_0.get(
    "/applications/{supplier_id}/employees/{guid}/unreliable/status",
    responses={
        200: {"model": StatusEmployeeSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def get_status_unreliable_employee(
    supplier_id: str = Path(..., description="Код поставщика"),
    guid: str = Path(..., description="GUID сотрудника"),
    service: OutsourcingEmployeeService = Depends(Provide[OutsourcingContainer.employee_service]),
):
    """
    Получает статус сотрудника в базе неблагонадежных сотрудников по GUID в 1С
    """
    try:
        data = await service.employee_unreliable_status(supplier_id=supplier_id, employee_guid=guid)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return StatusEmployeeSuccessResponseData(data=data)


@v1_0.get(
    "/employees/work_time/{supplier_id}/{date_from}/{date_to}/{store}",
    responses={
        200: {"model": EmployeesWorkTimeSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_employees_work_time(
    supplier_id: str = Path(..., description="Код поставщика"),
    date_from: Optional[str] = Path(..., description="Период с..."),
    date_to: Optional[str] = Path(..., description="Период по..."),
    store: Optional[str] = Path(..., description="Магазин"),
    service: OutsourcingEmployeeService = Depends(Provide[OutsourcingContainer.employee_service]),
):
    """
    Получает сотрудников и вид работ по направлению за указанный период на магазине
    """
    try:
        data = await service.get_employees_work_time(
            supplier_id=supplier_id, store=store, date_from=date_from, date_to=date_to
        )
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return EmployeesWorkTimeSuccessResponseData(data=data)


@v1_0.get(
    "/work_type",
    responses={
        200: {"model": EmployeesWorkTypeSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_employees_work_type(
    service: OutsourcingService = Depends(Provide[OutsourcingContainer.outsourcing_service]),
):
    """
    Получает сотрудников и вид работ по направлению за указанный период на магазине
    """
    try:
        data = await service.get_employees_work_type()
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return EmployeesWorkTypeSuccessResponseData(data=data)


@v1_0.post(
    "/applications/complete_work/{supplier_id}",
    responses={
        200: {"model": ApplicationsSuccessResponseData, "description": "Ok"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_complete_application(
    supplier_id: str = Path(..., description="Код поставщика"),
    body: OutsourcingApplicationCompleteBody = Body(...),
    user: User = Depends(get_user),
    service: OutsourcingService = Depends(Provide[OutsourcingContainer.outsourcing_service]),
):
    """ "
    Завершение работы с заявкой
    """
    try:
        res = await service.add_application_complete(supplier_id, body, user)
        data = OutsourcingApplicationComplete(status=res)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return OutsourcingApplicationCompleteData(data=data)


@v1_0.post(
    "/application/day/split/{supplier_id}",
    responses={
        200: {"model": ApplicationsSuccessResponseData, "description": "Ok"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_application_day_split(
    supplier_id: str = Path(..., description="Код поставщика"),
    body: OutsourcingApplicationSplitBody = Body(...),
    user: User = Depends(get_user),
    service: OutsourcingService = Depends(Provide[OutsourcingContainer.outsourcing_service]),
):
    """ "
    Разбиение заявки
    """
    try:
        logger.info("Попытка разбиения заявки на аутсорс по: %s", supplier_id)
        data = await service.add_application_day_split(supplier_id, body, user)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return OutsourcingApplicationSplitData(data=data)
