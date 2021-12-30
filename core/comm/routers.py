from fastapi import APIRouter, Request, Response
import json

from core.srv.config import LKP_1C_HEADERS, LKP_1C_URL
from core.srv.func.func import get_user, request_post_to_1c, request_to_1c

from core.scheduledelivery.schemas.responses import AvailableShopsSuccessResponseData, \
    AvailableWaresGroupsSuccessResponseData, AvailableProducersSuccessResponseData, AvailableTempModeSuccessResponseData
from core.base.schemas.responses import ErrorResponseData

router = APIRouter()


@router.get("/core/user/segments")
async def api_segments(request: Request):
    """
    Эндпоинт для доступа к сегментам из 1С
    """
    user = await get_user(request)
    url = f'{LKP_1C_URL}core/user/segments/{user.UUID}'
    return await request_to_1c(url)


@router.get("/core/user/suppliers")
async def api_segments(request: Request):
    """
    Получить доступных контрагентов
    """
    user = await get_user(request)
    url = f'{LKP_1C_URL}core/user/suppliers/{user.UUID}'
    return await request_to_1c(url)


@router.get("/undersupply/supplier/tablecomposition/{supplier_id}/{status}/{start}/{end}")
async def api_undersupply_table(supplier_id, status, start, end):
    """
    Получить состав таблицы рабочего стола поставщика
    """
    url = f'{LKP_1C_URL}undersupply/supplier/tableComposition/{supplier_id}/{status}/{start}/{end}/'
    return await request_to_1c(url)


@router.get("/undersupply/operations/batch/parameters/{order_num}/{order_date}/{nom_code}/{state}/{arrive_date}/{"
            "start}/{end}")
async def api_undersupply_params(order_num, order_date, nom_code, state, arrive_date, start, end):
    """
    Получить параметры групповой операции
    """
    if start is not None and end is not None:
        url = f'{LKP_1C_URL}undersupply/operations/batch/parameters/{order_num}/{order_date}/{nom_code}/' \
              f'{state}/{arrive_date}/{start}/{end}/'
    else:
        url = f'{LKP_1C_URL}undersupply/operations/batch/parameters/{order_num}/{order_date}/{nom_code}/{state}/' \
              f'{arrive_date}/'
    return await request_to_1c(url)


@router.post("/undersupply/order/status")
async def api_set_status(request: Request):
    """
    Поменять статус заказа
    """
    url = LKP_1C_URL + 'undersupply/order/status/'
    content = await request_post_to_1c(url, request)

    return {'resultCode': content.get('error'),
            'messages': content.get('messages'),
            'data': []}


@router.get("/undersupply/reason/all")
async def api_reason_all():
    """
    Получить причину недопоставки
    """
    url = LKP_1C_URL + 'undersupply/reason/all/'
    return await request_to_1c(url)


@router.get("/core/shops")
async def get_shops():
    """
    Эндпоинт для получения списка магазинов
    """
    url = LKP_1C_URL + 'core/shops'
    return await request_to_1c(url)


@router.post("/undersupply/excel")
async def api_set_excel(request: Request):
    """
    Загрузить информацию о недопоставках из excel
    """
    url = LKP_1C_URL + 'undersupply/excel/'
    content = await request_post_to_1c(url, request)

    return {'resultCode': content.get('error'),
            'messages': content.get('messages'),
            'data': []}


@router.get("/undersupply/excel/supplier/{state}/{contr_code}/{shops_code}/{nom_code}/{order_code}/{order_date}")
async def save_undersupply(state, contr_code, shops_code, nom_code, order_code, order_date):
    """
    Сохранить данные рабочего стола недопоставок(Менеджер)
    """
    url = LKP_1C_URL + f'undersupply/excel/supplier/{state}/{contr_code}/{shops_code}/{nom_code}/{order_code}/{order_date}'
    return await request_to_1c(url)


@router.get("/undersupply/penalty/information/supplier/{code}")
async def get_penalty(code):
    """
    Сформировать уведомление о штрафах поставщику
    """
    url = LKP_1C_URL + f'/undersupply/penalty/information/supplier/{code}'

    return await request_to_1c(url)


@router.get("/undersupply/penalty/registry/supplier/{contr_code}/{start}/{end}")
async def get_registry(contr_code, start, end):
    """
    Получить состав реестра штрафов поставщика
    """
    url = LKP_1C_URL + f'/undersupply/penalty/registry/supplier/{contr_code}/{start}/{end}'
    return await request_to_1c(url)


@router.get("/undersupply/penalty/supplier/paymentoptions")
async def get_payment():
    """
    Получить значения перечисления "ВариантыОплатыШтрафа"
    """
    url = LKP_1C_URL + f'/undersupply/penalty/supplier/paymentOptions'
    return await request_to_1c(url)


@router.post("/undersupply/penalty/registry/supplier/save")
async def api_save_registry(request: Request):
    """
    Записать изменения формы реестра штрафов поставщика
    """
    url = LKP_1C_URL + 'undersupply/penalty/registry/supplier/save'
    content = await request_post_to_1c(url, request)
    return {'resultCode': content.get('error'),
            'messages': content.get('messages'),
            'data': []}


@router.get("/core/segments")
async def get_segments():
    """
    Получить сегменты
    """
    url = LKP_1C_URL + '/core/segments'
    return await request_to_1c(url)


@router.post('/undersupply/penalty/registry/supplier/confirm')
async def api_confirm_registry(request: Request):
    """
    Сформировать счет на оплату
    """
    url = LKP_1C_URL + 'undersupply/penalty/registry/supplier/confirm'
    content = await request_post_to_1c(url, request)
    return {'resultCode': content.get('error'),
            'messages': content.get('messages'),
            'data': []}


@router.get("/available_shops/{supplier_id}",
            responses={
                200: {"model": AvailableShopsSuccessResponseData, "description": "Success api formats shops"},
                400: {"model": ErrorResponseData, "description": "Api formats shops error"}
            })
async def api_formats_shops(response: Response, supplier_id):
    """
    Получает формат магазинов, список магазинов доступные поставщику
    """
    url = f'{LKP_1C_URL}core/supplier/available_shops/{supplier_id}'
    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    return AvailableShopsSuccessResponseData(data=json.loads(result.body).get('data'))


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
    result = await request_to_1c(url)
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
    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    return AvailableProducersSuccessResponseData(data=json.loads(result.body).get('data'))


@router.get("/available_temp_mode/{supplier_id}",
            responses={
                200: {"model": AvailableTempModeSuccessResponseData, "description": "Success api available producers"},
                400: {"model": ErrorResponseData, "description": "Api available producers error"}
            })
async def api_available_producers(response: Response, supplier_id):
    """
    Получает список температурных режимов доступных поставщику
    """
    # url = f'{LKP_1C_URL}core/supplier/available_temp_mode/{supplier_id}'
    # result = await request_to_1c(url)
    # if result.status_code and result.status_code >= 400:
    #     response.status_code = result.status_code
    #     return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    # data = json.loads(result.body).get('data')
    data = [{"id": "0", "value": "+22"},
         {"id": "1", "value": "+2+6"},
         {"id": "00000000-0000-0000-0000-000000000000", "value": "Пустое"}
         ]
    return AvailableTempModeSuccessResponseData(data=data)