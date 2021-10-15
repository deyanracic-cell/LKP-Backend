import ast
import json
import datetime
from typing import Union
from fastapi import FastAPI
from functools import wraps

import requests
from bson import ObjectId
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from core.auth.models import User
from core.srv.config import HEADERS
from core.srv.db.mongodb import engine
from core.srv.func.http_client import AsyncHttpClient
from core.srv.security.dependencies import (user_authorized, has_access)
from core.srv.config import AUTHORIZED_ZONE, AUTHORIZED_PATH
from core.base.models import UserSendedSmsResult

async_api_client = AsyncHttpClient()


def handle_errors(code):
    if (code == 404):
        raise HTTPException(status_code=404, detail="Not found")
    elif (code == 500):
        raise HTTPException(status_code=500, detail="непредвиденная ошибка")


async def request_to_1c(url: str):
    res = None
    try:
        res = await async_api_client.get(url=url, headers=HEADERS)
        # res = requests.get(url, headers=HEADERS)
        # res.encoding = 'utf-8'
        handle_errors(res.get("status_code"))
        content = res.get("body")
    except HTTPException as e:
        return JSONResponse(status_code=e.status_code,
                            content={'resultCode': 1,
                                     'messages': [e.detail] if res is None else [e.detail,
                                                                                 res.get(
                                                                                     "body")],
                                     'data': []})
    except Exception:
        return JSONResponse(status_code=400, content={'resultCode': 1,
                                                      'messages': ['недоступен сервер 1с'],
                                                      'data': []})

    return JSONResponse(status_code=200, content={'resultCode': content['error'],
                                                  'messages': content['messages'],
                                                  'data': content['data']})


async def request_post_to_1c(url: str, request: Request):
    try:
        # res = requests.post(url, headers=HEADERS, data=await request.body())
        res = await async_api_client.post(url=url, headers=HEADERS, data=await request.body())
        # res.encoding = 'utf-8'
        handle_errors(res.get("status_code"))
        return res.get("body")
    except HTTPException as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail)
    except Exception as e:
        raise HTTPException(status_code=400, detail="недоступен сервер 1с")


async def get_user(request: Request = None , raw_token=None):
    if not raw_token:
        raw_token = request.headers.get('Authorization')
    try:
        token = raw_token.split(' ')[1]
    except Exception:
        raise HTTPException(status_code=401, detail="неавторизованный пользователь")
    user = await engine.find_one(User, User.access_token == token)
    return user


def to_object_id(id: str) -> Union[ObjectId, None]:
    try:
        return ObjectId(id)
    except:
        return None


def permission(perm, method):
    """
    Декоратор для проверки прав у пользователя на роутер
    """

    def get_result(call_next):
        @wraps(call_next)
        async def wrapper(*args, **kwargs):
            user= None
            if 'user' in kwargs:
                user = kwargs['user']
            if user is None:
                if 'authorization' in kwargs:
                    user = await get_user(raw_token=kwargs['authorization'])
                elif 'request' in kwargs:
                    token = kwargs['request'].cookies.get('token')
                    user = await user_authorized(token) if token else None

            if not await has_access(user, perm, method):
                if 'request' in kwargs:
                    kwargs['request'].state.error = "Нет прав на операцию"
                response = JSONResponse(status_code=401, content={"error": "Нет прав на операцию"})
            else:
                response = await call_next(*args, **kwargs)
            return response

        return wrapper

    return get_result

def authorized_path_append(app: FastAPI) -> None:
    """
    Добавляем пути роутов, которые нуждаются в атворизации чеез админку
    """

    for route in app.routes:
        if hasattr(route, 'tags') and AUTHORIZED_ZONE in route.tags:
            AUTHORIZED_PATH.append(route.path_regex)

async def get_item_user(request):
    userlogin = request.cookies.get('userlogin')
    user = await engine.find_one(User, User.login == userlogin)
    return user


async def delete_user_sended_sms_result() -> None:
    """
    Удалить записи старше одного дня
    """
    collection = engine.get_collection(UserSendedSmsResult)
    del_date = datetime.datetime.now() - datetime.timedelta(days=1)
    await collection.delete_many({'date': {'$lte': del_date}})
