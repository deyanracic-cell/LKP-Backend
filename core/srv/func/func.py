import datetime
from typing import Any, Union
from fastapi import FastAPI
from functools import wraps
from bson import ObjectId
import stringcase
from odmantic import Model
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from core.auth.models import User
from core.base.models import UserSendedSmsResult
from core.srv.messages_log import MessagesLog
from core.srv.config import LKP_1C_HEADERS
from core.srv.db.mongodb import engine
from core.srv.security.dependencies import (user_authorized, has_access)
from core.srv.config import AUTHORIZED_ZONE, AUTHORIZED_PATH
from fastapi import status
from core.srv.func.http_client import AsyncBaseApi

async_api_client = AsyncBaseApi()


def handle_errors(code):
    if code == status.HTTP_404_NOT_FOUND:
        raise HTTPException(status_code=404, detail="Not found")
    elif code == status.HTTP_500_INTERNAL_SERVER_ERROR:
        raise HTTPException(status_code=500, detail="непредвиденная ошибка")


async def request_to_1c(url: str):
    res = None
    try:
        res = await async_api_client.get(url=url, headers=LKP_1C_HEADERS)
        status_code = res.get("status_code")
        handle_errors(status_code)
        content = res.get("body")
        if status_code is None:
            err_mess = res.get("error").message if not res.get("error") is None else ''
            messages_log = MessagesLog()
            messages_log.error(message=f'Error message: {err_mess}; url: {url}',
                               definition='request_to_1c')

            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='недоступен сервер 1с')

    except HTTPException as e:
        return JSONResponse(status_code=e.status_code,
                            content={'resultCode': 1,
                                     'messages': [e.detail] if res is None else [e.detail, res.get("body")],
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
        res = await async_api_client.post(url=url, headers=LKP_1C_HEADERS, data=await request.body())
        # res.encoding = 'utf-8'
        handle_errors(res.get("status_code"))

        return res.get("body")
    except HTTPException as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail)
    except Exception as e:
        raise HTTPException(status_code=400, detail="недоступен сервер 1с")


async def request_post_to_1c_with_body(body, url: str):
    try:
        res = await async_api_client.post(url=url, headers=LKP_1C_HEADERS, json=body)
        handle_errors(res.get("status_code"))
        body = res.get("body")
        if body.get("error"):
            raise HTTPException(status_code=400, detail=body.get("messages")[0] or "непредвиденная ошибка")
        return body
    except HTTPException as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail)


async def request_put_to_1c(url: str, body, params: dict = None):
    try:
        res = await async_api_client.put(url=url, headers=LKP_1C_HEADERS, json=body, params=params)
        handle_errors(res.get("status_code"))
        body = res.get("body")
        if body and body.get("error"):
            raise HTTPException(status_code=400, detail=body.get("messages")[0] or res.get("error"))
        return body
    except HTTPException as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail)


async def request_put_to_1c_with_body(body, url: str):
    try:
        res = await async_api_client.put(url=url, headers=LKP_1C_HEADERS, json=body)
        handle_errors(res.get("status_code"))
        body = res.get("body")
        if body.get("error"):
            raise HTTPException(status_code=400, detail=(body.get("messages")[0] if body.get("messages") else
                                                         "непредвиденная ошибка"))
        return body
    except HTTPException as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail)


async def get_user(request: Request = None, raw_token=None):
    if not raw_token:
        raw_token = request.headers.get('Authorization')
    try:
        token = raw_token.split(' ')[1]
    except Exception:
        raise HTTPException(status_code=401, detail="неавторизованный пользователь")
    user = await engine.find_one(User, User.access_token == token)
    return user


async def get_user_legitim(request: Request = None, raw_token=None):
    if not raw_token:
        raw_token = request.headers.get('Authorization')
    try:
        token = raw_token.split(' ')[1]
    except Exception:
        raise HTTPException(status_code=401, detail="неавторизованный пользователь")
    pipeline = [
        {
            "$match": {"access_token": token}
        },
        {
            "$lookup": {
                "from": "legitimacy",
                "let": {"chk_leg": "$chk_legitimacy"},
                "pipeline": [
                    {"$match": {"enabled": {"$eq": True}}},
                    {"$addFields": {"id": {"$convert": {"input": "$_id", "to": "string"}}}},
                    {"$addFields": {"check": {"$in": ["$id", "$$chk_leg.id"]}}},
                    {"$match": {"check": {"$eq": False}}},
                    {"$project": {"_id": 0}},
                    {"$sort": {"priority": 1}}
                ],
                "as": "obj_legitimacy"
            }
        },
        {"$addFields": {"need_chk_legitimacy": {"$in": [False, "$obj_legitimacy.check"]}}}
    ]
    # в obj_legitimacy выводим только те пункты, которые пользователь не подтвердил
    collection = engine.get_collection(User)
    data = []
    async for user in collection.aggregate(pipeline):
        data.append(User.parse_doc(user))
    return data[0] if len(data) != 0 else None


def to_object_id(id: str) -> Union[ObjectId, None]:
    try:
        return ObjectId(id)
    except:
        return None


async def delete_user_sended_sms_result() -> None:
    """
    Удалить записи старше одного дня
    """
    collection = engine.get_collection(UserSendedSmsResult)
    del_date = datetime.datetime.now() - datetime.timedelta(days=1)
    await collection.delete_many({'date': {'$lte': del_date}})


def permission(perm, method):
    """
    Декоратор для проверки прав у пользователя на роутер
    """

    def get_result(call_next):
        @wraps(call_next)
        async def wrapper(*args, **kwargs):
            user = None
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


def keys_to_camelcase(data: Union[list, dict, Model]) -> Any:
    """
    Функция для преобразования snake_case в camelCase
    """
    if not isinstance(data, (list, dict, Model)):
        if isinstance(data, bson.objectid.ObjectId):
            return str(data)
        else:
            return data
    if isinstance(data, list):
        res = [keys_to_camelcase(item) for item in data]
        return res
    if isinstance(data, dict):
        for key in list(data):
            data[stringcase.camelcase(key)] = keys_to_camelcase(data.pop(key))
        return data
    if isinstance(data, Model):
        return keys_to_camelcase(data.dict())


def camel_case(func):
    """
    Декоратор для преобразования response из snake_case в camelCase
    """

    @wraps(func)
    async def wrapper(*args, **kwargs):
        result = await func(*args, **kwargs)
        return keys_to_camelcase(result)

    return wrapper
