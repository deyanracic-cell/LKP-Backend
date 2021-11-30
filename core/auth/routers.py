import json
from datetime import datetime

from fastapi import APIRouter, Body, Request, status
from fastapi.responses import PlainTextResponse, Response
from starlette.exceptions import HTTPException
from phonenumbers import NumberParseException
from starlette.status import HTTP_400_BAD_REQUEST
from starlette.background import BackgroundTasks
from core.auth.schemas.body import AuthBySmsBody, ConfirmSmsBody, RefreshBody, AuthLoginBody, LegitimacyBody
from core.auth.schemas.data import TokenData,ProfileData, AuthUserData
from core.auth.schemas.responses import AuthBySmsSuccessResponseData, \
    ConfirmSmsSuccessResponseData, RefreshTokenSuccessResponseData, AuthLoginSuccessResponseData, \
    AuthMeSuccessResponseData, CheckFormSuccessResponseData, SmsResultSuccessResponseData

from core.base.schemas.responses import SuccessResponseData, ErrorResponseData
from core.srv.config import LKP_1C_URL
from core.srv.db.mongodb import engine
from core.srv.func.func import get_user, request_to_1c, get_user_legitim
from core.srv.security.token import (ACCESS_TOKEN_EXPIRE_MINUTES,
                                     create_access_token, create_refresh_token,
                                     decode_token)
from core.srv.api.sms import get_info_sms

from .models import User, Phone

router = APIRouter()


async def user_get_services(dbuser):
    await dbuser.check_need_chk_legitimacy()
    services = []
    if dbuser.need_chk_legitimacy is False:
        """
        Заполнение доступных сервисов
        """
        # url = LKP_1C_URL + 'core/services/' + "4e2cff84-09f1-4ee0-8eb9-6f4cad5fad66"
        url = LKP_1C_URL + 'core/services/' + dbuser.UUID
        result = await request_to_1c(url)

        status_code = result.status_code
        if status_code and status_code >= 400:
            raise HTTPException(
                status_code=status_code, detail=json.loads(result.body).get('messages')
            )

        # return result

        services_1C = json.loads(result.body)

        if services_1C.get('resultCode') == 1:
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST, detail=services_1C['messages']
            )
        services = services_1C.get('data')
    return services

async def authorizate(dbuser):
    """
    Это надо переделать. Явно указываем уид админа 1с.
    """
    if not dbuser.UUID:
        # dbuser.UUID = '1dc541ca-86db-4483-a996-8707e1debcf0'  # Временное решение
        dbuser.UUID = 'db171404-b2f0-4928-a23c-f2ffba7593e0'
    # dbuser.UUID = 'db171404-b2f0-4928-a23c-f2ffba7593e0'
    dbuser.services = await user_get_services(dbuser)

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
    return dbuser


@router.post("/login",
             responses={
                 200: {"model": AuthLoginSuccessResponseData, "description": "Success authorization"},
                 400: {"model": ErrorResponseData, "description": "Authorization error"}
             })
async def login(user: AuthLoginBody = Body(..., embed=True)):
    dbuser = await engine.find_one(User, User.login == user.login)
    if not dbuser or not dbuser.check_password(user.password):
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail="Incorrect email or password"
        )
    dbuser =  await authorizate(dbuser)
    data = TokenData.create_from_user(user=dbuser)
    return AuthLoginSuccessResponseData(data=data)


@router.post("/confirm_sms",
             responses={
                 200: {"model": ConfirmSmsSuccessResponseData, "description": "Success authorization"},
                 400: {"model": ErrorResponseData, "description": "Authorization error"}
             })
async def confirm_sms(response: Response,
                      body: ConfirmSmsBody = Body(...)):
    dbuser = await engine.find_one(User, User.login == body.login)
    if not dbuser:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail="Incorrect login"
        )
    try:
        await dbuser.check_authorization_code(body.code)
        phone = Phone(body.phone)
        phone.is_valid_number()
    except HTTPException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=[e.detail])
    except NumberParseException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=["Введенные данные не похожи на номер телефона. "
                                           "Проверьте правильность введенных данных."])
    dbuser.phone = phone.number
    dbuser.code = None
    await engine.save(dbuser)
    dbuser =  await authorizate(dbuser)
    data = TokenData.create_from_user(user=dbuser)
    return ConfirmSmsSuccessResponseData(data=data)


@router.get("/check_form/{login}",
            responses={
                200: {"model": CheckFormSuccessResponseData, "description": "Success found user"},
                400: {"model": ErrorResponseData, "description": "Found user error"}
            })
async def check_form(login):
    dbuser = await engine.find_one(User, User.login == login)
    if not dbuser:
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST, detail="Incorrect login"
        )
    data = ProfileData.create_from_user(user=dbuser)
    return CheckFormSuccessResponseData(data=data)


@router.post("/sms",
             responses={
                 200: {"model": AuthBySmsSuccessResponseData, "description": "Sms was sent successfully"},
                 400: {"model": ErrorResponseData, "description": "Sms sent error"}
             })
async def sendsms(response: Response, background_tasks: BackgroundTasks, body: AuthBySmsBody = Body(...)):
    try:
        phone = Phone(body.phone)
        dbuser = await engine.find_one(User, User.login == body.login)
        if not dbuser:
            raise HTTPException(status_code=HTTP_400_BAD_REQUEST, detail="Incorrect login"
            )
        phone.is_valid_number()
    except HTTPException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=[e.detail])
    except NumberParseException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=["Введенные данные не похожи на номер телефона. "
                                           "Проверьте правильность введенных данных."])


    await dbuser.send_code(background_tasks, phone.number)
    data = AuthUserData.create_from_user(user=dbuser)
    return AuthBySmsSuccessResponseData(messages=["Успешно"],
                                        data=data)


@router.get('/sms_result/{login}/{phone}',
            responses={
                200: {"model": SmsResultSuccessResponseData, "description": "Sms was sent successfully"},
                400: {"model": ErrorResponseData, "description": "Sms sent error"}
            })
async def sms_sended_result(request: Request, login, phone):
    user = await engine.find_one(User, User.login == login)
    if user is None:
        raise HTTPException(status_code=401, detail="Пользователь не найден")

    item = await get_info_sms(phone=phone, code=user.code)
    if item:
        await engine.delete(item)
        if item.sended == False:
            raise HTTPException(status_code=401, detail=item.text)
        else:
            return SmsResultSuccessResponseData(data=item)

    else:
        return SmsResultSuccessResponseData()


@router.delete("/login",
               responses={
                   200: {"model": SuccessResponseData, "description": "Success logout"},
                   400: {"model": ErrorResponseData, "description": "Logout error"}
               })
async def logout(request: Request):
    user = await get_user(request)
    if user is None:
        raise HTTPException(status_code=401, detail="Неверный токен")
    else:
        user.access_token = None
        user.refresh_token = None
        await engine.save(user)
        return SuccessResponseData()


@router.post("/tokenrefresh",
             responses={
                 200: {"model": RefreshTokenSuccessResponseData, "description": "The token was successfully updated"},
                 400: {"model": ErrorResponseData, "description": "Token update error"}
             })
async def refresh(body: RefreshBody = Body(...)):
    """
    Получение новой пары токенов через refresh token
    """
    refresh_token = body.refreshToken

    if not refresh_token:
        raise HTTPException(status_code=401, detail="Не передан токен")

    decode_token(refresh_token)
    try:
        user = await engine.find_one(User, User.refresh_token == refresh_token)
        if user is None:
            raise HTTPException(status_code=401, detail="unauthorized user")
        user.access_token = create_access_token(data={"username": user.login})
        user.refresh_token = create_refresh_token(data={"username": user.login})
        await engine.save(user)
    except AttributeError:
        raise HTTPException(status_code=401, detail="Неверный токен")

    data = TokenData.create_from_user(user=user)
    return RefreshTokenSuccessResponseData(data=data)


@router.get("/me",
            responses={
                200: {"model": AuthMeSuccessResponseData, "description": "Success authorization"},
                400: {"model": ErrorResponseData, "description": "Authorization error"}
            })
async def me(request: Request):
    user = await get_user_legitim(request)
    if user is None:
        raise HTTPException(status_code=401, detail="Неверный токен")
    else:
        user.services = await user_get_services(user)
        await engine.save(user)
        data = ProfileData.create_from_user(user=user)
        return AuthMeSuccessResponseData(data=data)

@router.post("/send_legitimacy",
             responses={
                 200: {"model": SuccessResponseData, "description": "The legitimacy was successfully updated"},
                 400: {"model": ErrorResponseData, "description": "Legitimacy update error"}
             })
async def send_legitimacy(request: Request, body: LegitimacyBody = Body(...)):
    user = await get_user(request)
    dt = datetime.now()
    arr=[]
    for i in body.legitimacy:
        arr.append({'id': i, 'datetime': dt})
    user.chk_legitimacy = user.chk_legitimacy + arr
    user.services = await user_get_services(user)
    await engine.save(user)
    return SuccessResponseData()