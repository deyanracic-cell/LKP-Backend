from fastapi import APIRouter, Response, Request, Depends
from fastapi.params import Security, Query
from core.base.schemas.responses import ErrorResponseData
from core.api.apps.comm.containers import CommContainer
from core.api.apps.comm.exceptions import CommException
from core.api.apps.comm.schemas.responses import SuppliersSuccessResponseData, \
    SegmentsUserSuccessResponseData, ValuesSuccessResponseData
from core.api.apps.comm.service_v1 import CommService
from core.api.apps.scheduledelivery.schemas.responces import AvailableStoresSuccessResponseData, \
    AvailableWaresGroupsSuccessResponseData, AvailableProducersSuccessResponseData, AvailableTempModeSuccessResponseData
from core.srv.func.func import get_user
from core.srv.services.security.security import api_key_header
from dependency_injector.wiring import inject, Provide

v1_0 = APIRouter()


@v1_0.get("/core/user/segments", responses={
    200: {"model": SegmentsUserSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_user_segments(response: Response, request: Request,
                            authorization: str = Security(api_key_header),
                            service: CommService = Depends(Provide[CommContainer.comm_service])):
    """
    Получает сегментам из 1С
    """
    try:
        user = await get_user(request)
        data = await service.get_user_segments(user.UUID)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return SegmentsUserSuccessResponseData(data=data)


@v1_0.get("/core/user/suppliers", responses={
    200: {"model": SuppliersSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_suppliers(response: Response, request: Request,
                        authorization: str = Security(api_key_header),
                        service: CommService = Depends(Provide[CommContainer.comm_service])):
    """
    Получает доступных контрагентов
    """
    try:
        user = await get_user(request)
        data = await service.get_user_suppliers(user.UUID)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return SuppliersSuccessResponseData(data=data)


@v1_0.get("/core/stores", responses={
    200: {"model": ValuesSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_stores(response: Response, request: Request,
                     authorization: str = Security(api_key_header),
                     service: CommService = Depends(Provide[CommContainer.comm_service])):
    """
    Получае списка магазинов
    """
    try:
        data = await service.get_stores()
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return ValuesSuccessResponseData(data=data)


@v1_0.get("/core/segments", responses={
    200: {"model": ValuesSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_segments(response: Response, request: Request,
                       authorization: str = Security(api_key_header),
                       service: CommService = Depends(Provide[CommContainer.comm_service])):
    """
    Получает сегменты
    """
    try:
        data = await service.get_segments()
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return ValuesSuccessResponseData(data=data)


@v1_0.get("/available_stores/{supplier_id}",
          responses={
              200: {"model": AvailableStoresSuccessResponseData, "description": "Success api formats stores"},
              400: {"model": ErrorResponseData, "description": "Api formats stores error"}
          })
@inject
async def api_formats_stores(response: Response, request: Request,
                             authorization: str = Security(api_key_header),
                             supplier_id: str = Query(None, description="Код поставщика"),
                             service: CommService = Depends(Provide[CommContainer.comm_service])):
    """
    Получает формат магазинов, список магазинов доступные поставщику
    """
    try:
        data = await service.get_available_stores(supplier_id)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return AvailableStoresSuccessResponseData(data=data)


@v1_0.get("/available_wares_groups/{supplier_id}",
          responses={
              200: {"model": AvailableWaresGroupsSuccessResponseData, "description": "Success api available wares "
                                                                                     "groups"},
              400: {"model": ErrorResponseData, "description": "Api available wares groups error"}
          })
@inject
async def api_available_wares_groups(response: Response, request: Request,
                                     authorization: str = Security(api_key_header),
                                     supplier_id: str = Query(None, description="Код поставщика"),
                                     service: CommService = Depends(Provide[CommContainer.comm_service])):
    """
    Получает список товарных групп, доступных поставщику
    """
    try:
        data = await service.get_available_waresgroups(supplier_id)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return AvailableWaresGroupsSuccessResponseData(data=data)


@v1_0.get("/available_producers/{supplier_id}",
          responses={
              200: {"model": AvailableProducersSuccessResponseData, "description": "Success api available producers"},
              400: {"model": ErrorResponseData, "description": "Api available producers error"}
          })
@inject
async def api_available_producers(response: Response, request: Request,
                                  authorization: str = Security(api_key_header),
                                  supplier_id: str = Query(None, description="Код поставщика"),
                                  service: CommService = Depends(Provide[CommContainer.comm_service])):
    """
    Получает список производителей доступных поставщику
"""
    try:
        data = await service.get_available_producers(supplier_id)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return AvailableProducersSuccessResponseData(data=data)


@v1_0.get("/available_temp_modes/{supplier_id}",
          responses={
              200: {"model": AvailableTempModeSuccessResponseData, "description": "Success api available temp_modes"},
              400: {"model": ErrorResponseData, "description": "Api available temp_modes error"}
          })
@inject
async def api_available_temp_modes(response: Response, request: Request,
                                   authorization: str = Security(api_key_header),
                                   supplier_id: str = Query(None, description="Код поставщика"),
                                   service: CommService = Depends(Provide[CommContainer.comm_service])):
    """
    Получает список температурных режимов доступных поставщику
    """
    try:
        data = await service.get_available_temp_modes(supplier_id)
    except CommException as e:
        return ErrorResponseData(messages=e.args)

    return AvailableTempModeSuccessResponseData(data=data)
