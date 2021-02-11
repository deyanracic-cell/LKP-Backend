import ast
from datetime import datetime

import requests
from fastapi import APIRouter, Body, Request
from starlette.exceptions import HTTPException
from starlette.status import HTTP_400_BAD_REQUEST

from core.srv.config import HEADERS, LKP_1C_URL

from ..srv.db.mongodb import engine
from ..srv.security.token import (ACCESS_TOKEN_EXPIRE_MINUTES,
                                  create_access_token, create_refresh_token, decode_token)
from .models import User, UserInLogin
router = APIRouter()


@router.post("/login")
async def login(user: UserInLogin = Body(..., embed=True)):
    dbuser = await engine.find_one(User, User.login == user.login)
    print(user.login)
    print(dbuser.check_password(user.password))
    if dbuser is None or not dbuser.check_password(user.password):
        print(dbuser)
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail="Incorrect email or password"
        )
    if not dbuser.UUID:
        dbuser.UUID = '1dc541ca-86db-4483-a996-8707e1debcf0'  # Временное решение
    """
    Заполнение доступных сервисов
    """
    url = LKP_1C_URL + 'core/services/' + dbuser.UUID
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    dbuser.services = dict(content).get('data')
    """
    Заполнение списка поставщиков
    """
    url = LKP_1C_URL + 'core/user/suppliers/' + dbuser.UUID
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    content = ast.literal_eval(r.text)
    print(content)
    print(dict(content).get('data').get('suppliers'))
    dbuser.suppliers = dict(content).get('data').get('suppliers')
    print(dbuser.suppliers)
    dbuser.current_supplier = dict(content).get('data').get('currentSupplier')
    dbuser.access_token = create_access_token(data={"username": dbuser.login})
    dbuser.refresh_token = create_refresh_token(data={"username": dbuser.login})
    await engine.save(dbuser)
    dt = datetime.now().timestamp()
    data = {'access_token': dbuser.access_token,
            'refresh_token': dbuser.refresh_token,
            'expires_in': (dt + ACCESS_TOKEN_EXPIRE_MINUTES * 60) * 1000  # время с начала времен в милилсекундах +
            # время жизни токена
            }
    return dict({'resultCode': 0, 'messages': [], 'data': data})


@router.delete("/login")
async def logout(request: Request):
    try:
        raw_token = request.headers['Authorization']
        token = raw_token.split(' ')[1]
        user = await engine.find_one(User, User.access_token == token)
        if user is None:
            return dict({'resultCode': 1, 'messages': ['Не верный токен'],
                         'data': {'login': None, 'access_token': None}})
        else:
            user.access_token = None
            user.refresh_token = None
            await engine.save(user)
            return dict({'resultCode': 0, 'messages': ['Токен удален'],
                         'data': {}})
    except LookupError:
        return dict({'resultCode': 1, 'messages': ['Отсутствует токен'],
                     'data': {'login': None, 'access_token': None}})


@router.post("/tokenrefresh")
async def refresh(request: Request):
    """
    Получение новой пары токенов через refresh token
    """
    body = await request.body()
    str_body = body.decode("UTF-8")
    try:
        refresh = ast.literal_eval(str_body).get('refresh')
    except Exception:
        raise HTTPException(status_code=401, detail="Не передан токен")
    decode_token(refresh)
    try:
        user = await engine.find_one(User, User.refresh_token == refresh)
        user.access_token = create_access_token(data={"username": user.login})
        user.refresh_token = create_refresh_token(data={"username": user.login})
        await engine.save(user)
    except AttributeError:
        raise HTTPException(status_code=401, detail="Не авторизованный пользователь")
    dt = datetime.now().timestamp()
    data = {'access_token': user.access_token,
            'refresh_token': user.refresh_token,
            'expires_in': (dt + ACCESS_TOKEN_EXPIRE_MINUTES * 60) * 1000
            # время с начала времен в милилсекундах + время жизни токена
            }
    return dict({'resultCode': 0, 'messages': [], 'data': data})


@router.get("/me")
async def me(request: Request):
    try:
        raw_token = request.headers['Authorization']
        token = raw_token.split(' ')[1]
        decode_token(token)
        user = await engine.find_one(User, User.access_token == token)
        if user is None:
            return dict({'resultCode': 1, 'messages': ['Не верный токен'],
                         'data': {'login': None, 'access_token': None}})
        else:
            return dict({
                'resultCode': 0,
                'messages': [],
                'data': {'login': user.login,
                         'access_token': user.access_token,  # Зачем его передаем?
                         'email': user.email if user.email else 'test@test.test',
                         'name': user.name + user.surname if user.name else user.login,
                         'services': user.services,
                         'suppliers': user.suppliers,
                         'current_supplier': user.current_supplier
                         }

            })
    except LookupError:
        return dict({'resultCode': 1, 'messages': ['Отсутствует токен'],
                     'data': {'login': None, 'access_token': None}})
