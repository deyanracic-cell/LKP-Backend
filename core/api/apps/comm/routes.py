from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Body, Depends, Path, Request

from core.api.apps.comm.containers import CommContainer
from core.api.apps.comm.exceptions import CommException
from core.api.apps.comm.schemas.data import CommSerCurrentSupplierBody
from core.api.apps.comm.schemas.responses import (
    SegmentsUserSuccessResponseData,
    SuppliersSuccessResponseData,
    ValuesSuccessResponseData,
    WaresGroupsCommSuccessResponseData,
)
from core.api.apps.comm.service_v1 import CommService
from core.api.apps.scheduledelivery.schemas.responces import (
    AvailableProducersSuccessResponseData,
    AvailableStoresSuccessResponseData,
    AvailableTempModeSuccessResponseData,
    AvailableWaresGroupsSuccessResponseData, WaresGroupsFromSupplierResponseData,
)
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.srv.services.users.containers import UsersAppContainer
from core.srv.services.users.services.user import UserService

v1_0 = APIRouter()


@v1_0.get(
    "/core/user/segments",
    responses={
        200: {"model": SegmentsUserSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_user_segments(
    request: Request,
    user_service: UserService = Depends(Provide[UsersAppContainer.user_service]),
    service: CommService = Depends(Provide[CommContainer.comm_service]),
):
    """
    Получает сегменты из 1С
    """
    try:
        user = await user_service.get_user_by_request(request)
        data = await service.get_user_segments(user.UUID)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return SegmentsUserSuccessResponseData(data=data)


@v1_0.get(
    "/core/user/suppliers",
    responses={
        200: {"model": SuppliersSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_suppliers(
    request: Request,
    user_service: UserService = Depends(Provide[UsersAppContainer.user_service]),
    service: CommService = Depends(Provide[CommContainer.comm_service]),
):
    """
    Получает доступных контрагентов
    """
    try:
        user = await user_service.get_user_by_request(request)
        data = await service.get_user_suppliers(user.UUID)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return SuppliersSuccessResponseData(data=data)


@v1_0.get(
    "/core/stores",
    responses={
        200: {"model": ValuesSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_stores(service: CommService = Depends(Provide[CommContainer.comm_service])):
    """
    Получае списка магазинов
    """
    try:
        data = await service.get_stores()
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return ValuesSuccessResponseData(data=data)


@v1_0.get(
    "/core/segments",
    responses={
        200: {"model": ValuesSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_segments(service: CommService = Depends(Provide[CommContainer.comm_service])):
    """
    Получает сегменты
    """
    try:
        data = await service.get_segments()
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return ValuesSuccessResponseData(data=data)


@v1_0.get(
    "/core/wares_groups",
    responses={
        200: {"model": WaresGroupsCommSuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_wares_groups(service: CommService = Depends(Provide[CommContainer.comm_service])):
    """
    Получает группы товаров
    """
    try:
        data = await service.get_wares_groups()
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return WaresGroupsCommSuccessResponseData(data=data)


@v1_0.get(
    "/available_stores/{supplier_id}",
    responses={
        200: {"model": AvailableStoresSuccessResponseData, "description": "Success api formats stores"},
        400: {"model": ErrorResponseData, "description": "Api formats stores error"},
    },
)
@inject
async def api_formats_stores(
    supplier_id: str = Path(..., description="Код поставщика"),
    service: CommService = Depends(Provide[CommContainer.comm_service]),
):
    """
    Получает формат магазинов, список магазинов доступные поставщику
    """
    try:
        data = await service.get_available_stores(supplier_id)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return AvailableStoresSuccessResponseData(data=data)


@v1_0.get(
    "/available_wares_groups/{supplier_id}",
    responses={
        200: {"model": AvailableWaresGroupsSuccessResponseData, "description": "Success api available wares " "groups"},
        400: {"model": ErrorResponseData, "description": "Api available wares groups error"},
    },
)
@inject
async def api_available_wares_groups(
    supplier_id: str = Path(..., description="Код поставщика"),
    service: CommService = Depends(Provide[CommContainer.comm_service]),
):
    """
    Получает список товарных групп, доступных поставщику
    """
    try:
        data = await service.get_available_waresgroups(supplier_id)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return AvailableWaresGroupsSuccessResponseData(data=data)


@v1_0.get(
    "/available_producers/{supplier_id}",
    responses={
        200: {"model": AvailableProducersSuccessResponseData, "description": "Success api available producers"},
        400: {"model": ErrorResponseData, "description": "Api available producers error"},
    },
)
@inject
async def api_available_producers(
    supplier_id: str = Path(..., description="Код поставщика"),
    service: CommService = Depends(Provide[CommContainer.comm_service]),
):
    """
    Получает список производителей доступных поставщику
    """
    try:
        data = await service.get_available_producers(supplier_id)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return AvailableProducersSuccessResponseData(data=data)


@v1_0.get(
    "/available_temp_modes/{supplier_id}",
    responses={
        200: {"model": AvailableTempModeSuccessResponseData, "description": "Success api available temp_modes"},
        400: {"model": ErrorResponseData, "description": "Api available temp_modes error"},
    },
)
@inject
async def api_available_temp_modes(
    supplier_id: str = Path(..., description="Код поставщика"),
    service: CommService = Depends(Provide[CommContainer.comm_service]),
):
    """
    Получает список температурных режимов доступных поставщику
    """
    try:
        data = await service.get_available_temp_modes(supplier_id)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return AvailableTempModeSuccessResponseData(data=data)


@v1_0.post(
    "/user/set_current_supplier",
    responses={
        200: {"model": SuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def api_set_current_supplier(
    request: Request,
    user_service: UserService = Depends(Provide[UsersAppContainer.user_service]),
    body: CommSerCurrentSupplierBody = Body(...),
    service: CommService = Depends(Provide[CommContainer.comm_service]),
):
    """
    Устанавливает текущего поставщика
    """
    try:
        user = await user_service.get_user_by_request(request)
        await service.set_current_supplier(user.login, body.model_dump())
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()


@v1_0.get(
    "/supplier/wares_groups/{supplier_id}",
    responses={
        200: {"model": AvailableTempModeSuccessResponseData, "description": "Success api available temp_modes"},
        400: {"model": ErrorResponseData, "description": "Api available temp_modes error"},
    },
)
@inject
async def wares_groups_of_supplier(
    request: Request,
    user_service: UserService = Depends(Provide[UsersAppContainer.user_service]),
    service: CommService = Depends(Provide[CommContainer.comm_service]),
    supplier_id: str = Path(..., description="Код поставщика"),
):
    """
    Получает список температурных режимов доступных поставщику
    """
    try:
        user = await user_service.get_user_by_request(request)
        data = await service.get_wares_groups_from_suppliers(supplier_id ,user)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return WaresGroupsFromSupplierResponseData(data=data)
