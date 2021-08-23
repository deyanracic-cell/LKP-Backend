import ast
import json
from typing import Union

import requests
from bson import ObjectId
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from core.auth.models import User
from core.srv.config import HEADERS
from core.srv.db.mongodb import engine
from core.srv.func.http_client import AsyncHttpClient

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


async def get_user(request: Request):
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
