from fastapi import APIRouter, Body, Request, Header
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, Response
import requests
from ..srv.db.mongodb import engine
from core.auth.models import User
import ast

router = APIRouter()


@router.get("/test")
async def get_test(request: Request):
    response = RedirectResponse('http://rn-or09.samberi.com/lkp/hs/api/undersupplyTableComposition/224/%D0%9D%D0%B5%D0%B4%D0%BE%D0%BF%D0%BE%D1%81%D1%82%D0%B0%D0%B2%D0%BA%D0%B0/')
    response.headers['Authorization'] = 'Basic YWRtaW46MTIz'
    print(response.headers)
    return response


#TODO: Убрать заполнение идентификатора из эндпоинта
@router.get("/core/user/segments/")
async def api_segments(request: Request):
    '''
    Эндпоинт для доступа к сегментам из 1С
    '''
    raw_token = request.headers['Authorization']
    token = raw_token.split(' ')[1]
    user = await engine.find_one(User, User.access_token == token)
    user.UUID = '1dc541ca-86db-4483-a996-8707e1debcf0'
    await engine.save(user)
    # params = str(request.query_params)
    url = 'http://rn-or09.samberi.com/lkp/hs/api/core/user/segments/' + user.UUID
    headers = {'Authorization': 'Basic YWRtaW46MTIz'}
    r = requests.get(url, headers=headers)
    content = dict(r.content.decode('utf-8'))
    return dict({'resultCode': content['resultCode'],
                 'messages': content['messages'],
                 'data': content['data']})


@router.get("/undersupply/supplier/tableComposition/{kontragent_id}/{status}")
async def api_undersupply_table(request: Request):
    '''
    Получить состав таблицы рабочего стола поставщика
    '''
    kontr_id = request.path_params['kontragent_id']
    status = request.path_params['status']
    url = 'http://rn-or09.samberi.com/lkp/hs/api//undersupply/supplier/tableComposition/' + kontr_id + '/' + status + '/'
    headers = {'Authorization': 'Basic YWRtaW46MTIz'}
    r = requests.get(url, headers=headers)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return {'resultCode': 0,
            'messages': content['messages'],
            'data': content['data']}


@router.get("/undersupply/operations/batch/parameters/{orderNum}/{orderDate}/{nomCode}/{state}/{arriveDate}/{start}/{end}")
async def api_undersupply_params(request: Request):
    '''
    Получить параметры групповой операции
    '''
    orderNum = request.path_params['orderNum']
    orderDate = request.path_params['orderDate']
    nomCode = request.path_params['nomCode']
    state = request.path_params['state']
    arriveDate = request.path_params['arriveDate']
    try:
        start = request.path_params['start']
        end = request.path_params['end']
        url = ("http://rn-or09.samberi.com/lkp/hs/api/undersupply/operations/batch/parameters/"
               + orderNum + '/' + orderDate + '/' + nomCode + '/' + state + '/' + arriveDate + '/'
               + start + '/' + end + '/')
    except KeyError:
        url = ("http://rn-or09.samberi.com/lkp/hs/api/undersupply/operations/batch/parameters/"
               + orderNum + '/' + orderDate + '/' + nomCode + '/' + state + '/' + arriveDate + '/')
    headers = {'Authorization': 'Basic YWRtaW46MTIz'}
    r = requests.get(url, headers=headers)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return {'resultCode': 0,
            'messages': content['messages'],
            'data': content['data']}


@router.post("/undersupply/order/status")
async def api_set_status(request: Request):
    '''
    Поменять статус заказа
    '''
    url = 'http://rn-or09.samberi.com/lkp/hs/api//undersupply/order/status/'
    headers = {'Authorization': 'Basic YWRtaW46MTIz'}
    data = request.body()
    r = requests.post(url, headers=headers, data=request.body())
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return {'resultCode': 0,
            'messages': content['messages'],
            'data': content['data']}


@router.get("/undersupply/reason/all")
async def api_reason_all(request: Request):
    '''
    Получить причину недопоставки
    '''
    url = 'http://rn-or09.samberi.com/lkp/hs/api//undersupply/reason/all/'
    headers = {'Authorization': 'Basic YWRtaW46MTIz'}
    r = requests.get(url, headers=headers)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    return {'resultCode': 0,
            'messages': content['messages'],
            'data': content['data']}
