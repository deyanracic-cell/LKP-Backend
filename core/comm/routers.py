from fastapi import APIRouter, Request
# from fastapi.responses import RedirectResponse
import requests
from ..srv.db.mongodb import engine
from core.auth.models import User
from core.srv.config import LKP_1C_URL, HEADERS
import ast

router = APIRouter()


# @router.get("/test")
# async def get_test():
#     response = RedirectResponse(LKP_1C_URL + 'undersupplyTableComposition/224/%D0%9D%D0%B5%D0%B4%D0%BE%D0%BF%D0%BE%D1%81%D1%82%D0%B0%D0%B2%D0%BA%D0%B0/')
#     response.headers['Authorization'] = 'Basic YWRtaW46MTIz'
#     print(response.headers)
#     return response
#

#TODO: Убрать заполнение идентификатора из эндпоинта
@router.get("/core/user/segments/")
async def api_segments(request: Request):
    """
    Эндпоинт для доступа к сегментам из 1С
    """
    raw_token = request.headers['Authorization']
    token = raw_token.split(' ')[1]
    user = await engine.find_one(User, User.access_token == token)
    user.UUID = '1dc541ca-86db-4483-a996-8707e1debcf0'
    await engine.save(user)
    # params = str(request.query_params)
    url = LKP_1C_URL + 'core/user/segments/' + user.UUID
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return dict({'resultCode': 0,
                 'messages': content['messages'],
                 'data': content['data']})


#TODO: Убрать заполнение идентификатора из эндпоинта(нужно для тестирования)
@router.get("/core/user/suppliers/")
async def api_segments(request: Request):
    """
    Получить доступных контрагентов
    """
    raw_token = request.headers.get('Authorization')
    token = raw_token.split(' ')[1]
    user = await engine.find_one(User, User.access_token == token)
    user.UUID = '1dc541ca-86db-4483-a996-8707e1debcf0'
    await engine.save(user)
    url = LKP_1C_URL + 'core/user/suppliers/' + user.UUID
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return dict({'resultCode': 0,
                 'messages': content['messages'],
                 'data': content['data']})


@router.get("/undersupply/supplier/tableComposition/{kontragent_id}/{status}")
async def api_undersupply_table(request: Request):
    """
    Получить состав таблицы рабочего стола поставщика
    """
    kontr_id = request.path_params['kontragent_id']
    status = request.path_params['status']
    url = LKP_1C_URL + 'undersupply/supplier/tableComposition/' + kontr_id + '/' + status + '/'
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return {'resultCode': 0,
            'messages': content['messages'],
            'data': content['data']}


@router.get("/undersupply/operations/batch/parameters/{orderNum}/{orderDate}/{nomCode}/{state}/{arriveDate}/{start}/{end}")
async def api_undersupply_params(request: Request):
    """
    Получить параметры групповой операции
    """
    orderNum = request.path_params.get('orderNum')
    orderDate = request.path_params.get('orderDate')
    nomCode = request.path_params.get('nomCode')
    state = request.path_params.get('state')
    arriveDate = request.path_params.get('arriveDate')
    start = request.path_params.get('start')
    end = request.path_params.get('end')
    if start is not None and end is not None:
        url = (LKP_1C_URL + "undersupply/operations/batch/parameters/"
               + orderNum + '/' + orderDate + '/' + nomCode + '/' + state + '/' + arriveDate + '/'
               + start + '/' + end + '/')
    else:
        url = (LKP_1C_URL + "undersupply/operations/batch/parameters/"
               + orderNum + '/' + orderDate + '/' + nomCode + '/' + state + '/' + arriveDate + '/')
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return {'resultCode': 0,
            'messages': content['messages'],
            'data': content['data']}


@router.post("/undersupply/order/status")
async def api_set_status(request: Request):
    """
    Поменять статус заказа
    """
    url = LKP_1C_URL + 'undersupply/order/status/'
    r = requests.post(url, headers=HEADERS, data= await request.body())
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return {'resultCode': dict(content).get('error'),
            'messages': dict(content).get('messages'),
            'data': []}


@router.get("/undersupply/reason/all")
async def api_reason_all():
    """
    Получить причину недопоставки
    """
    url = 'http://rn-or09.samberi.com/lkp/hs/api/undersupply/reason/all/'
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    res_code = 0
    try:
        content = ast.literal_eval(r.text)
    except Exception:
        return {'resultCode': 1,
                'messages': 'Упал сервер 1с',
                'data': content['data']}

    return {'resultCode': res_code,
            'messages': content['messages'],
            'data': content['data']}


@router.get("/core/shops")
async def get_shops(request: Request):
    """
    Эндпоинт для получения списка магазинов
    """
    url = LKP_1C_URL + 'core/shops'
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return dict({'resultCode': 0,
                 'messages': content['messages'],
                 'data': content['data']})