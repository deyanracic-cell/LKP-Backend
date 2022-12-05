from fastapi import APIRouter, Response, Body, Request, Depends, status
from starlette.exceptions import HTTPException
from fastapi.params import Security, Query

from core.api.apps.wares.service_vTEST import WaresServiceTEST
from core.base.schemas.responses import ErrorResponseData
from core.api.apps.wares.containers import WaresContainer
from core.api.apps.wares.exceptions import WaresException
from core.api.apps.wares.schemas.responses import ApplicationsSuccessResponseData, ValueSuccessResponseData
from core.srv.services.security.security import api_key_header
from dependency_injector.wiring import inject, Provide

v1_0 = APIRouter()


@v1_0.get("/applications/{supplier_id}", responses={
    200: {"model": ApplicationsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_applications(response: Response,
                           authorization: str = Security(api_key_header),
                           supplier_id: str = Query(None, description="Код поставщика"),
                           wares_group: str = Query(None, description="Товарная группа",
                                                    alias="waresGroup"),
                           author_me: bool = Query(None, description="Автор",
                                                   alias="authorMe"),
                           date_from: str = Query(None, description="Дата начала",
                                                   alias="dateFrom"),
                           date_to: str = Query(None, description="Дата конца",
                                                   alias="dateTo"),
                           service: WaresServiceTEST = Depends(
                               Provide[WaresContainer.wares_service_test])):
    """
    Получает заявки на формированеи номенклатуры
    """
    try:
        data = await service.get_applications(supplier_id, wares_group, author_me, date_from, date_to)
    except WaresException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationsSuccessResponseData(data=data)


@v1_0.get("/wares_groups/{supplier_id}", responses={
    200: {"model": ValueSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_wares_groups(response: Response,
                           authorization: str = Security(api_key_header),
                           supplier_id: str = Query(None, description="Код поставщика"),
                           service: WaresServiceTEST = Depends(
                               Provide[WaresContainer.wares_service_test])):
    """
    Получает список групп товаров
    """
    try:
        data = await service.get_wares_groups(supplier_id)
    except WaresException as e:
        return ErrorResponseData(messages=e.args)

    return ValueSuccessResponseData(data=data)
