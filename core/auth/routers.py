from fastapi import APIRouter, Body, Request
from starlette.exceptions import HTTPException
from starlette.status import HTTP_400_BAD_REQUEST
from core.srv.security.token import decode_token, ExpiredSignatureError
from ..srv.security.token import create_access_token, create_refresh_token, ACCESS_TOKEN_EXPIRE_MINUTES
from ..srv.db.mongodb import engine
from .models import User, UserInLogin
import ast
from datetime import datetime
router = APIRouter()


@router.post("/login")
async def login(user: UserInLogin = Body(..., embed=True)):
    dbuser = await engine.find_one(User, User.login == user.login)
    if dbuser is None or not dbuser.check_password(user.password):
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail="Incorrect email or password"
        )
    dbuser.access_token = create_access_token(data={"username": dbuser.login})
    dbuser.refresh_token = create_refresh_token(data={"username": dbuser.login})
    await engine.save(dbuser)
    dt = datetime.now().timestamp()
    data = {'access_token': dbuser.access_token,
            'refresh_token': dbuser.refresh_token,
            'expires_in': (dt + ACCESS_TOKEN_EXPIRE_MINUTES * 60) * 1000 # время с начала времен в милилсекундах + время жизни токена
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
    body = await request.body()
    str_body = body.decode("UTF-8")
    try:
        refresh = ast.literal_eval(str_body).get('refresh')
    except Exception:
        raise HTTPException(status_code=401, detail="Не передан токен")
    try:
        decode_token(refresh)
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Токен протух")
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
            'expires_in': (dt + ACCESS_TOKEN_EXPIRE_MINUTES * 60) * 1000 # время с начала времен в милилсекундах + время жизни токена
            }
    return dict({'resultCode': 0, 'messages': [], 'data': data})


@router.get("/me")
async def me(request: Request):
    try:
        raw_token = request.headers['Authorization']
        token = raw_token.split(' ')[1]
        user = await engine.find_one(User, User.access_token == token)
        if user is None:
             return dict({'resultCode': 1, 'messages': ['Не верный токен'],
                          'data': {'login': None, 'access_token': None}})
        else:
            return dict({'resultCode': 0, 'messages': [],
                         'data': {'login': user.login, 'access_token': user.access_token}})
    except LookupError:
        return dict({'resultCode': 1, 'messages': ['Отсутствует токен'],
                     'data': {'login': None, 'access_token': None}})


@router.get("/test")
async def get_test(request: Request):
    return [{'Test': "", 'Comment': ""}, ]


@router.post("/test")
async def post_test(request: Request):
    body = await request.body()
    if len(body) > 0:
        return [{'Test': "", 'Comment': ""}, body]
    else: return [{'Test': "", 'Comment': "Пустое тело запроса"}, ]