import ast
from core.auth.models import User
from core.srv.config import HEADERS
import requests
from core.srv.db.mongodb import engine
import json
from starlette.exceptions import HTTPException
from fastapi import Request

def request_to_1c(url):
    try:
        r = requests.get(url, headers=HEADERS)
        r.encoding = 'utf-8'

        content = json.loads(r.text)
    except Exception:
        return {'resultCode': 1,
                'messages': 'недоступен сервер 1с',
                'data': []}

    return {'resultCode': content['error'],
            'messages': content['messages'],
            'data': content['data']}


async def request_post_to_1c(url: str, request: Request):
    try:
        r = requests.post(url, headers=HEADERS, data= await request.body())
        r.encoding = 'utf-8'

        return ast.literal_eval(r.text)
    except Exception:
        raise HTTPException(status_code=400, detail="недоступен сервер 1с")
        # return {'resultCode': 1,
        #         'messages': 'недоступен сервер 1с',
        #         'data': []}


async def get_user(request: Request):
    raw_token = request.headers.get('Authorization')
    try:
        token = raw_token.split(' ')[1]
    except Exception:
        raise HTTPException(status_code=401, detail="неавторизованный пользователь")
    user = await engine.find_one(User, User.access_token == token)
    return user
