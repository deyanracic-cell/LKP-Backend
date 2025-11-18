import logging

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Query
from fastapi.params import Body, Param, Path
from starlette.exceptions import HTTPException

from core.api.apps.auth.models import User
from core.api.apps.merchandising.containers import MerchandisingContainer
from core.api.apps.merchandising.schemas.schedule.body import ScheduleCreate, ScheduleUpdate
from core.api.apps.merchandising.schemas.schedule.data import TemplateCreate, TemplateRegister, TemplateUpdate
from core.api.apps.merchandising.schemas.schedule.responses import (
    SchedulesListSuccessResponseData,
    ScheduleSuccessResponseData,
    TemplateCreateSuccessResponseData,
    TemplateRegisterSuccessResponseData,
    TemplatesListSuccessResponseData,
    TemplateSuccessFullInfoResponseData,
    TemplateSuccessResponseData,
)
from core.api.apps.merchandising.services.v1.schedule import MerchandiserScheduleService
from core.base.schemas.responses import ErrorResponseData
from core.srv.dependencies import get_user

logger = logging.getLogger(__name__)

v1_0 = APIRouter()
v1_0_no_protection = APIRouter()


@v1_0.get(
    "/schedules",
    responses={
        200: {"model": SchedulesListSuccessResponseData, "description": "Success"},
        400: {"model": ErrorResponseData, "description": "Bad request"},
    },
)
@inject
async def get_schedules(
    supplier_id: str = Param(..., alias="supplierId", description="Код поставщика"),
    start: int = Query(0, description="Смещение для пагинации"),
    size: int = Query(20, description="Количество записей на странице"),
    filter: str = Query("[]", description="Фильтры в формате JSON"),
    sort: str = Query("[]", description="Сортировка в формате JSON"),
    service: MerchandiserScheduleService = Depends(Provide[MerchandisingContainer.merchandisers_schedule_service]),
    user: User = Depends(get_user),
):
    try:
        logger.info("Попытка получения графиков по: %s", supplier_id)

        data, total = await service.get_schedules_list(start, size, filter, sort, user, supplier_id)

        logger.info("Ответ от 1С: %s ", data)
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return SchedulesListSuccessResponseData(data=data, total=total)


@v1_0.post(
    "/schedules",
    responses={
        200: {"model": ScheduleSuccessResponseData, "description": "Success"},
        400: {"model": ErrorResponseData, "description": "Bad request"},
    },
)
@inject
async def create_schedule(
    body: ScheduleCreate = Body(...),
    user: User = Depends(get_user),
    service: MerchandiserScheduleService = Depends(Provide[MerchandisingContainer.merchandisers_schedule_service]),
):
    try:
        logger.info("Попытка создания графика по: %s", body.supplier_id)

        data = await service.create_schedule(body, user)

        logger.info("Ответ от 1С: %s ", data)
    except HTTPException as e:
        return ErrorResponseData(messages=[e.detail])
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleSuccessResponseData(data=data)


@v1_0.get(
    "/schedules/{schedule_id}",
    responses={
        200: {"model": ScheduleSuccessResponseData, "description": "Success"},
        400: {"model": ErrorResponseData, "description": "Bad request"},
    },
)
@inject
async def get_schedule(
    supplier_id: str = Param(..., alias="supplierId", description="Код поставщика"),
    schedule_id: str = Path(..., description="Идентификатор графика"),
    user: User = Depends(get_user),
    service: MerchandiserScheduleService = Depends(Provide[MerchandisingContainer.merchandisers_schedule_service]),
):
    try:
        logger.info("Попытка получения графика по: %s", supplier_id)

        data = await service.get_schedule(schedule_id, user, supplier_id)

        logger.info("Ответ от 1С: %s ", data)
    except HTTPException as e:
        return ErrorResponseData(messages=[e.detail])
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleSuccessResponseData(data=data)


@v1_0.patch(
    "/schedules/{schedule_id}",
    responses={
        200: {"model": ScheduleSuccessResponseData, "description": "Success"},
        400: {"model": ErrorResponseData, "description": "Bad request"},
    },
)
@inject
async def update_schedule(
    schedule_id: str,
    body: ScheduleUpdate = Body(...),
    user: User = Depends(get_user),
    service: MerchandiserScheduleService = Depends(Provide[MerchandisingContainer.merchandisers_schedule_service]),
):
    try:
        logger.info("Попытка изменения графика по: %s", body.supplier_id)

        data = await service.update_schedule(schedule_id, body, user)

        logger.info("Ответ от 1С: %s ", data)
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleSuccessResponseData(data=data)


@v1_0.get(
    "/schedules/templates/list",
    responses={
        200: {"model": TemplatesListSuccessResponseData, "description": "Success"},
        400: {"model": ErrorResponseData, "description": "Bad request"},
    },
)
@inject
async def get_schedule_templates(
    supplier_id: str = Param(..., alias="supplierId", description="Код поставщика"),
    service: MerchandiserScheduleService = Depends(Provide[MerchandisingContainer.merchandisers_schedule_service]),
    user: User = Depends(get_user),
):
    """
    Получение списка шаблонов графиков
    """
    try:
        logger.info("Попытка получения списка шаблонов графиков по: %s", supplier_id)

        data = await service.get_schedule_templates_list(supplier_id, user)

        logger.info("Ответ от 1С: %s ", data)
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return TemplatesListSuccessResponseData(data=data)


@v1_0.post(
    "/schedules/templates/create",
    responses={
        200: {"model": TemplateCreateSuccessResponseData, "description": "Success"},
        400: {"model": ErrorResponseData, "description": "Bad request"},
    },
)
@inject
async def create_schedule_template(
    supplier_id: str = Param(..., alias="supplierId", description="Код поставщика"),
    body: TemplateCreate = Body(...),
    user: User = Depends(get_user),
    service: MerchandiserScheduleService = Depends(Provide[MerchandisingContainer.merchandisers_schedule_service]),
):
    """
    Создание нового шаблона графика
    """
    try:
        logger.info("Попытка создания шаблона графика по: %s", body.supplier_id)

        data = await service.create_schedule_template(body, user, supplier_id)

        logger.info("Ответ от 1С: %s ", data)
    except HTTPException as e:
        return ErrorResponseData(messages=[e.detail])
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return TemplateCreateSuccessResponseData(data=data)


@v1_0.get(
    "/schedules/templates/template/{guid}",
    responses={
        200: {"model": TemplateSuccessFullInfoResponseData, "description": "Success"},
        400: {"model": ErrorResponseData, "description": "Bad request"},
    },
)
@inject
async def get_schedule_template(
    supplier_id: str = Param(..., alias="supplierId", description="Код поставщика"),
    guid: str = Path(..., description="Идентификатор шаблона"),
    user: User = Depends(get_user),
    service: MerchandiserScheduleService = Depends(Provide[MerchandisingContainer.merchandisers_schedule_service]),
):
    """
    Получение детальной информации по шаблону графика
    """
    try:
        logger.info("Попытка получения детальной информации шаблона графика по: %s", supplier_id)

        data = await service.get_schedule_template(guid, user, supplier_id)

        logger.info("Ответ от 1С: %s ", data)
    except HTTPException as e:
        return ErrorResponseData(messages=[e.detail])
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return TemplateSuccessFullInfoResponseData(data=data)


@v1_0.patch(
    "/schedules/templates/template/{guid}",
    responses={
        200: {"model": TemplateSuccessResponseData, "description": "Success"},
        400: {"model": ErrorResponseData, "description": "Bad request"},
    },
)
@inject
async def update_schedule_template(
    guid: str = Path(..., description="Идентификатор шаблона"),
    body: TemplateUpdate = Body(...),
    user: User = Depends(get_user),
    service: MerchandiserScheduleService = Depends(Provide[MerchandisingContainer.merchandisers_schedule_service]),
):
    """
    Обновление шаблона графика
    """
    try:
        logger.info("Попытка изменения шаблона графика по: %s", body.supplier_id)

        data = await service.update_schedule_template(guid, body, user)

        logger.info("Ответ от 1С: %s ", data)
    except HTTPException as e:
        return ErrorResponseData(messages=[e.detail])
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return TemplateSuccessResponseData(data=data)


@v1_0.post(
    "/schedules/{guid}/register",
    responses={
        200: {"model": TemplateRegisterSuccessResponseData, "description": "Success"},
        400: {"model": ErrorResponseData, "description": "Bad request"},
    },
)
@inject
async def register_schedule_template(
    guid: str = Path(..., description="Идентификатор шаблона"),
    body: TemplateRegister = Body(...),
    user: User = Depends(get_user),
    service: MerchandiserScheduleService = Depends(Provide[MerchandisingContainer.merchandisers_schedule_service]),
):
    """
    Создание нового шаблона графика
    """
    try:
        logger.info("Попытка регистрации шаблона графика по: %s", body.supplier_id)

        data = await service.register_schedule_template(user, body, guid)

        logger.info("Ответ от 1С: %s ", data)
    except HTTPException as e:
        return ErrorResponseData(messages=[e.detail])
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return TemplateRegisterSuccessResponseData(data=data)
