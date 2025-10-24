import logging
from uuid import UUID

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends
from fastapi.params import Body, Path, Query, Param
from starlette.responses import JSONResponse

from core.api.apps.auth.models import User
from core.api.apps.merchandising.containers import MerchandisingContainer
from core.api.apps.merchandising.exceptions import (
    MerchandiserEmployeeNotFoundException,
    MerchandiserEmployeePhotoException,
    MerchandiserEmployeeValidationException,
)
from core.api.apps.merchandising.schemas.employee.body import MerchandiserCreate, MerchandiserUpdate
from core.api.apps.merchandising.schemas.employee.responses import (
    MerchandiserCreateSuccessResponseData,
    MerchandiserPhotoSuccessResponseData,
    MerchandiserListSuccessResponseData,
    MerchandiserSuccessResponseData,
)
from core.api.apps.merchandising.services.v1.services import MerchandiserService
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.srv.dependencies import get_user

logger = logging.getLogger(__name__)

v1_0 = APIRouter()
v1_0_no_protection = APIRouter()


@v1_0.get(
    "/merchandisers",
    responses={
        200: {"model": MerchandiserListSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def get_merchandisers(
        supplier_id: str = Param(..., alias="supplierId", description="Код поставщика"),
        start: int = Query(0, description="Смещение для пагинации"),
        size: int = Query(20, description="Количество записей на странице"),
        filter: str = Query("[]", description="Фильтры в формате JSON"),
        sort: str = Query("[]", description="Сортировка в формате JSON"),
        service: MerchandiserService = Depends(Provide[MerchandisingContainer.merchandiser_employee_service]),
        user: User = Depends(get_user),
):
    """
    Получает список мерчендайзеров с пагинацией, фильтрацией и сортировкой
    """
    try:
        logger.info("Попытка получения списка мерчендайзеров по: %s", supplier_id)

        data, total = await service.get_merchandisers_list(start, size, filter, sort, user, supplier_id)

        logger.info("Ответ от 1С: %s ", data)
    except MerchandiserEmployeeValidationException as e:
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return MerchandiserListSuccessResponseData(data=data, total=total)


@v1_0.post(
    "/merchandisers",
    responses={
        200: {"model": MerchandiserSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def create_merchandiser(
        body: MerchandiserCreate = Body(...),
        user: User = Depends(get_user),
        service: MerchandiserService = Depends(Provide[MerchandisingContainer.merchandiser_employee_service]),
):
    """
    Создает нового мерчендайзера
    """
    try:
        logger.info("Попытка создания мерчендайзера по: %s", body.supplier_id)

        data = await service.create_merchandiser(body, user)

        logger.info("Ответ от 1С: %s ", data)
    except MerchandiserEmployeeValidationException as e:
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return MerchandiserCreateSuccessResponseData(data=data)


@v1_0.get(
    "/merchandisers/{merchandiser_guid}",
    responses={
        200: {"model": MerchandiserSuccessResponseData, "description": "OK"},
        404: {"model": ErrorResponseData, "description": "Not found"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def get_merchandiser(
        supplier_id: str = Param(..., alias="supplierId", description="Код поставщика"),
        merchandiser_guid: UUID = Path(..., description="GUID мерчендайзера"),
        user: User = Depends(get_user),
        service: MerchandiserService = Depends(Provide[MerchandisingContainer.merchandiser_employee_service]),
):
    """
    Получает информацию о мерчендайзере по его GUID
    """
    try:
        logger.info("Попытка получить мерчендайзера по: %s", supplier_id)

        data = await service.get_merchandiser_details(merchandiser_guid, supplier_id, user)

        logger.info("Ответ от 1С: %s ", data)
    except MerchandiserEmployeeNotFoundException as e:
        return ErrorResponseData(messages=e.args, status_code=404)
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return MerchandiserSuccessResponseData(data=data)


@v1_0.patch(
    "/merchandisers/{merchandiser_guid}",
    responses={
        200: {"model": MerchandiserSuccessResponseData, "description": "OK"},
        404: {"model": ErrorResponseData, "description": "Not found"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def update_merchandiser(
        merchandiser_guid: UUID = Path(..., description="GUID мерчендайзера"),
        body: MerchandiserUpdate = Body(...),
        user: User = Depends(get_user),
        service: MerchandiserService = Depends(Provide[MerchandisingContainer.merchandiser_employee_service]),
):
    """
    Обновляет информацию о мерчендайзере
    """
    try:
        logger.info("Попытка обновить мерчендайзера по: %s", body.supplier_id)

        data = await service.update_merchandiser(merchandiser_guid, body, user)

        logger.info("Ответ от 1С: %s ", data)
    except MerchandiserEmployeeNotFoundException as e:
        return ErrorResponseData(messages=e.args, status_code=404)
    except MerchandiserEmployeeValidationException as e:
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        return ErrorResponseData(messages=[e.detail])

    return MerchandiserSuccessResponseData(data=data)


@v1_0.get(
    "/merchandisers/{merchandiser_guid}/photo",
    responses={
        200: {"model": MerchandiserPhotoSuccessResponseData, "description": "OK"},
        404: {"model": ErrorResponseData, "description": "Not found"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def get_merchandiser_photo(
        supplier_id: str = Param(..., alias="supplierId", description="Код поставщика"),
        merchandiser_guid: UUID = Path(..., description="GUID мерчендайзера"),
        user: User = Depends(get_user),
        service: MerchandiserService = Depends(Provide[MerchandisingContainer.merchandiser_employee_service]),
):
    """
    Получает фото мерчендайзера
    """
    try:
        logger.info("Попытка получить фото мерчендайзера по: %s", supplier_id)

        data = await service.get_merchandiser_photo(merchandiser_guid, supplier_id, user)

        logger.info("Ответ от 1С: %s ", data)
    except MerchandiserEmployeeNotFoundException as e:
        return ErrorResponseData(messages=e.args, status_code=404)
    except MerchandiserEmployeePhotoException as e:
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        return ErrorResponseData(messages=e.args)

    return data if isinstance(data, JSONResponse) else MerchandiserPhotoSuccessResponseData(data=data)
