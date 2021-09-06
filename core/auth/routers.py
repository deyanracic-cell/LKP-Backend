import json
from datetime import datetime
from random import randint
import phonenumbers

from fastapi import APIRouter, Body, Request
from starlette.exceptions import HTTPException
from starlette.status import HTTP_400_BAD_REQUEST

from core.srv.config import LKP_1C_URL
from core.srv.db.mongodb import engine
from core.srv.func.func import get_user, request_to_1c
from core.srv.security.token import (ACCESS_TOKEN_EXPIRE_MINUTES,
                                     create_access_token, create_refresh_token,
                                     decode_token)

from .models import User, UserInLogin, UserPhoneConfirm

router = APIRouter()


@router.post("/login")
async def login(user: UserInLogin = Body(..., embed=True)):
    dbuser = await engine.find_one(User, User.login == user.login)
    if not dbuser or not dbuser.check_password(user.password):
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail="Incorrect email or password"
        )
    """
    Это надо переделать. Явно указываем уид админа 1с.
    """
    if not dbuser.UUID:
        # dbuser.UUID = '1dc541ca-86db-4483-a996-8707e1debcf0'  # Временное решение
        dbuser.UUID = 'db171404-b2f0-4928-a23c-f2ffba7593e0'
    # dbuser.UUID = 'db171404-b2f0-4928-a23c-f2ffba7593e0'
    """
    Заполнение доступных сервисов
    """
    url = LKP_1C_URL + 'core/services/' + dbuser.UUID
    result = await request_to_1c(url)

    status_code = result.status_code
    if status_code and status_code >= 400:
        return result

    services_1C = json.loads(result.body)

    if services_1C.get('resultCode') == 1:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail=services_1C['messages']
        )
    dbuser.services = services_1C.get('data')

    """
    Заполнение списка поставщиков
    """
    url = LKP_1C_URL + 'core/user/suppliers/' + dbuser.UUID
    result = await request_to_1c(url)
    status_code = result.status_code
    if status_code and status_code >= 400:
        return result

    suppliers = json.loads(result.body)
    if suppliers['resultCode'] == 1:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail=suppliers['messages']
        )

    dbuser.suppliers = suppliers.get('data').get('suppliers')
    dbuser.current_supplier = suppliers.get('data').get('currentSupplier')
    dbuser.access_token = create_access_token(data={"username": dbuser.login})
    dbuser.refresh_token = create_refresh_token(data={"username": dbuser.login})
    await engine.save(dbuser)
    dt = datetime.now().timestamp()
    data = {'access_token': dbuser.access_token,
            'refresh_token': dbuser.refresh_token,
            'expires_in': (dt + ACCESS_TOKEN_EXPIRE_MINUTES * 60) * 1000  # время с начала времен в милилсекундах +
            # время жизни токена
            }
    return {'resultCode': 0, 'messages': [], 'data': data}


@router.post("/confirm_sms")
async def confirm_sms(user: UserPhoneConfirm = Body(..., embed=True)):
    dbuser = await engine.find_one(User, User.login == user.login)
    if not dbuser:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail="Incorrect login"
        )
    if not phonenumbers.is_valid_number(phonenumbers.parse(user.phone, 'RU')):
        return {'resultCode': 1, 'messages': ['Номер не прошел SMS-валидацию'], 'data': []}
    if dbuser.code != user.code:
        return {'resultCode': 1, 'messages': ['Неправильный код'], 'data': []}
    dbuser.phone = user.phone
    dbuser.code = None
    await engine.save(dbuser)
    """
    Это надо переделать. Явно указываем уид админа 1с.
    """
    if not dbuser.UUID:
        # dbuser.UUID = '1dc541ca-86db-4483-a996-8707e1debcf0'  # Временное решение
        dbuser.UUID = 'db171404-b2f0-4928-a23c-f2ffba7593e0'
    # dbuser.UUID = 'db171404-b2f0-4928-a23c-f2ffba7593e0'
    """
    Заполнение доступных сервисов
    """
    url = LKP_1C_URL + 'core/services/' + dbuser.UUID
    result = await request_to_1c(url)

    status_code = result.status_code
    if status_code and status_code >= 400:
        return result

    services_1C = json.loads(result.body)

    if services_1C.get('resultCode') == 1:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail=services_1C['messages']
        )
    dbuser.services = services_1C.get('data')

    """
    Заполнение списка поставщиков
    """
    url = LKP_1C_URL + 'core/user/suppliers/' + dbuser.UUID
    result = await request_to_1c(url)
    status_code = result.status_code
    if status_code and status_code >= 400:
        return result

    suppliers = json.loads(result.body)
    if suppliers['resultCode'] == 1:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail=suppliers['messages']
        )

    dbuser.suppliers = suppliers.get('data').get('suppliers')
    dbuser.current_supplier = suppliers.get('data').get('currentSupplier')
    dbuser.access_token = create_access_token(data={"username": dbuser.login})
    dbuser.refresh_token = create_refresh_token(data={"username": dbuser.login})
    await engine.save(dbuser)
    dt = datetime.now().timestamp()
    data = {'access_token': dbuser.access_token,
            'refresh_token': dbuser.refresh_token,
            'expires_in': (dt + ACCESS_TOKEN_EXPIRE_MINUTES * 60) * 1000  # время с начала времен в милилсекундах +
            # время жизни токена
            }
    return {'resultCode': 0, 'messages': [], 'data': data}
    # return {'resultCode': 0}

@router.get("/check_form/{login}")
async def check_form(login):
    dbuser = await engine.find_one(User, User.login == login)
    if not dbuser:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail="Incorrect login"
        )
    return {'resultCode': 0, 'messages': [], 'data': dbuser}


@router.get("/send_sms/{login}/{phone}")
async def send_sms(login, phone):
    dbuser = await engine.find_one(User, User.login == login)
    if not dbuser:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail="Incorrect login"
        )
    try:
        code = randint(1000, 9999)
        # send_sms(phone, code)
        dbuser.code = code
        await engine.save(dbuser)
    except Exception as e:
        data = {'resultCode': 1, 'messages': [e], 'data': []}
    else:
        data = {'resultCode': 0,
                'data': {'code': code}
                }
    return data


@router.delete("/login")
async def logout(request: Request):
    user = await get_user(request)
    if user is None:
        return {'resultCode': 1, 'messages': ['Неверный токен'],
                'data': {}}
    else:
        user.access_token = None
        user.refresh_token = None
        await engine.save(user)
        return dict({'resultCode': 0, 'messages': ['Токен удален'],
                     'data': {}})


@router.post("/tokenrefresh")
async def refresh(request: Request, body: dict = Body(...)):
    """
    Получение новой пары токенов через refresh token
    """
    refresh_token = body.get("refresh")
    decode_token(refresh_token)
    user = await engine.find_one(User, User.refresh_token == refresh_token)
    if user is None:
        raise HTTPException(status_code=401, detail="unauthorized user")
    user.access_token = create_access_token(data={"username": user.login})
    user.refresh_token = create_refresh_token(data={"username": user.login})
    await engine.save(user)
    dt = datetime.now().timestamp()
    data = {'access_token': user.access_token,
            'refresh_token': user.refresh_token,
            'expires_in': (dt + ACCESS_TOKEN_EXPIRE_MINUTES * 60) * 1000
            # время с начала времен в милилсекундах + время жизни токена
            }
    return {'resultCode': 0, 'messages': [], 'data': data}


@router.get("/me")
async def me(request: Request):
    user = await get_user(request)
    if user is None:
        return {'resultCode': 1, 'messages': ['Неверный токен'],
                'data': {}}
    else:
        return {
            'resultCode': 0,
            'messages': [],
            'data': {'login': user.login,
                     'access_token': user.access_token,  # Зачем его передаем?
                     'email': user.email,
                     'name': user.name if user.name else user.login,
                     'roles': user.services,
                     'suppliers': user.suppliers,
                     'current_supplier': user.current_supplier,
                     'phone': user.phone,
                     'not_use_phone': user.not_use_phone
                     }
        }


from fastapi import BackgroundTasks
from core.srv.api.sms import send_sms


@router.post("/send_sms")
def send_sms_route(background_tasks: BackgroundTasks) -> None:
    phone = "79141796245"
    message = "Hello"
    background_tasks.add_task(send_sms, phone, message)
