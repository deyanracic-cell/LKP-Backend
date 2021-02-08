import ast

import requests
from fastapi import APIRouter, Request

from core.auth.models import User
from core.srv.config import HEADERS, LKP_1C_URL

from ..srv.db.mongodb import engine

router = APIRouter()


@router.get("/core/user/segments/")
async def api_segments(request: Request):
    """
    Эндпоинт для доступа к сегментам из 1С
    """
    raw_token = request.headers['Authorization']
    token = raw_token.split(' ')[1]
    user = await engine.find_one(User, User.access_token == token)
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
    url = LKP_1C_URL + 'core/user/suppliers/' + user.UUID
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return dict({'resultCode': 0,
                 'messages': content['messages'],
                 'data': content['data']})


@router.get("/undersupply/supplier/tableComposition/{contragent_id}/{status}")
async def api_undersupply_table(request: Request):
    """
    Получить состав таблицы рабочего стола поставщика
    """
    contr_id = request.path_params['contragent_id']
    status = request.path_params['status']
    url = LKP_1C_URL + 'undersupply/supplier/tableComposition/' + contr_id + '/' + status + '/'
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return {'resultCode': 0,
            'messages': content['messages'],
            'data': content['data']}


@router.get("/undersupply/operations/batch/parameters/{orderNum}/{orderDate}/{nomCode}/{state}/{arriveDate}/{start}/{"
            "end}")
async def api_undersupply_params(request: Request):
    """
    Получить параметры групповой операции
    """
    order_num = request.path_params.get('orderNum')
    order_date = request.path_params.get('orderDate')
    nom_code = request.path_params.get('nomCode')
    state = request.path_params.get('state')
    arrive_date = request.path_params.get('arriveDate')
    start = request.path_params.get('start')
    end = request.path_params.get('end')
    if start is not None and end is not None:
        url = (LKP_1C_URL + "undersupply/operations/batch/parameters/"
               + order_num + '/' + order_date + '/' + nom_code + '/' + state + '/' + arrive_date + '/'
               + start + '/' + end + '/')
    else:
        url = (LKP_1C_URL + "undersupply/operations/batch/parameters/"
               + order_num + '/' + order_date + '/' + nom_code + '/' + state + '/' + arrive_date + '/')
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
    url = LKP_1C_URL + '/undersupply/reason/all/'
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    res_code = 0
    try:
        content = ast.literal_eval(r.text)
    except Exception:
        return {'resultCode': 1,
                'messages': 'Упал сервер 1с',
                'data': []}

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


# @router.get("/core/transfer")
# async def get_shops(request: Request):
#     """
#     Эндпоинт периодического импорта изменений из 1С
#     """
#     url = LKP_1C_URL + 'core/transfer'
#     r = requests.get(url, headers=HEADERS)
#     r.encoding = 'utf-8'
#     content = ast.literal_eval(r.text)
#
#     return dict({'resultCode': 0,
#                  'messages': content['messages'],
#                  'data': content['data']})
