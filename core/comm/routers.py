import json

from fastapi import APIRouter, Request, Response
from core.srv.config import LKP_1C_URL
from core.srv.func.func import get_user
from core.scheduledelivery.schemas.responses import AvailableStoresSuccessResponseData, \
    AvailableWaresGroupsSuccessResponseData, AvailableProducersSuccessResponseData, AvailableTempModeSuccessResponseData
from core.base.schemas.responses import ErrorResponseData
from core.srv.services.client_1c.containers import Client1cContainer

router = APIRouter()

# ToDo Необходимо все роуты заявязать на зависимость от сервиса. В серисе будет клиент 1С
client1c = Client1cContainer().service()


@router.get("/core/user/segments")
async def api_segments(request: Request):
    """
    Эндпоинт для доступа к сегментам из 1С
    """
    user = await get_user(request)
    url = f'{LKP_1C_URL}core/user/segments/{user.UUID}'
    return await client1c.get(url)


@router.get("/core/user/suppliers")
async def api_segments(request: Request):
    """
    Получить доступных контрагентов
    """
    user = await get_user(request)
    url = f'{LKP_1C_URL}core/user/suppliers/{user.UUID}'
    return await client1c.get(url)


@router.get("/core/stores")
async def get_stores():
    """
    Эндпоинт для получения списка магазинов
    """
    url = LKP_1C_URL + 'core/stores'
    return await client1c.get(url)


@router.get("/core/segments")
async def get_segments():
    """
    Получить сегменты
    """
    url = LKP_1C_URL + '/core/segments'
    return await client1c.get(url)


@router.get("/available_stores/{supplier_id}",
            responses={
                200: {"model": AvailableStoresSuccessResponseData, "description": "Success api formats stores"},
                400: {"model": ErrorResponseData, "description": "Api formats stores error"}
            })
async def api_formats_stores(response: Response, supplier_id):
    """
    Получает формат магазинов, список магазинов доступные поставщику
    """
    url = f'{LKP_1C_URL}core/supplier/available_stores/{supplier_id}'
    result = await client1c.get(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    return AvailableStoresSuccessResponseData(data=json.loads(result.body).get('data'))


@router.get("/available_wares_groups/{supplier_id}",
            responses={
                200: {"model": AvailableWaresGroupsSuccessResponseData, "description": "Success api available wares "
                                                                                       "groups"},
                400: {"model": ErrorResponseData, "description": "Api available wares groups error"}
            })
async def api_available_wares_groups(response: Response, supplier_id):
    """
    Получает список товарных групп, доступных поставщику
    """
    url = f'{LKP_1C_URL}core/supplier/available_segments/{supplier_id}'
    result = await client1c.get(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    return AvailableWaresGroupsSuccessResponseData(data=json.loads(result.body).get('data'))


@router.get("/available_producers/{supplier_id}",
            responses={
                200: {"model": AvailableProducersSuccessResponseData, "description": "Success api available producers"},
                400: {"model": ErrorResponseData, "description": "Api available producers error"}
            })
async def api_available_producers(response: Response, supplier_id):
    """
    Получает список производителей доступных поставщику
    """
    url = f'{LKP_1C_URL}core/supplier/available_producers/{supplier_id}'
    result = await client1c.get(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    return AvailableProducersSuccessResponseData(data=json.loads(result.body).get('data'))


@router.get("/available_temp_modes/{supplier_id}",
            responses={
                200: {"model": AvailableTempModeSuccessResponseData, "description": "Success api available temp_modes"},
                400: {"model": ErrorResponseData, "description": "Api available temp_modes error"}
            })
async def api_available_temp_modes(response: Response, supplier_id):
    """
    Получает список температурных режимов доступных поставщику
    """
    url = f'{LKP_1C_URL}schedule_delivery/supplier/available_temp_modes/{supplier_id}'
    result = await client1c.get(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    data = json.loads(result.body).get('data')
    return AvailableTempModeSuccessResponseData(data=data)