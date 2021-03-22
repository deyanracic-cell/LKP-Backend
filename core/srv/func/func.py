from core.auth.models import User
from core.srv.config import HEADERS
import requests
from core.srv.db.mongodb import engine
import json
from starlette.exceptions import HTTPException


def request_to_1c(url):
    r = requests.get(url, headers=HEADERS)
    r.encoding = 'utf-8'
    res_code = 0
    try:
        content = json.loads(r.text)
    except Exception:
        return {'resultCode': 1,
                'messages': 'недоступен сервер 1с',
                'data': []}

    return {'resultCode': content['error'],
            'messages': content['messages'],
            'data': content['data']}


async def get_user(request):
    raw_token = request.headers.get('Authorization')
    try:
        token = raw_token.split(' ')[1]
    except Exception:
        raise HTTPException(status_code=401, detail="неавторизованный пользователь")
    user = await engine.find_one(User, User.access_token == token)
    return user
