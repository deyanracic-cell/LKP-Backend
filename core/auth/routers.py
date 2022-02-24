import json
import jwt
from datetime import datetime
from fastapi import APIRouter, Body, Request, status
from fastapi.responses import Response
from starlette.exceptions import HTTPException
from phonenumbers import NumberParseException
from starlette.background import BackgroundTasks
from core.auth.schemas.body import AuthBySmsBody, ConfirmSmsBody, RefreshBody, AuthLoginBody, LegitimacyBody
from core.auth.schemas.data import TokenData, ProfileData, AuthUserData, SmsResultData
from core.auth.schemas.responses import AuthBySmsSuccessResponseData, \
    ConfirmSmsSuccessResponseData, RefreshTokenSuccessResponseData, AuthLoginSuccessResponseData, \
    AuthMeSuccessResponseData, CheckFormSuccessResponseData, SmsResultSuccessResponseData
from core.base.schemas.responses import SuccessResponseData, ErrorResponseData
from core.srv.config import LKP_1C_URL, FAILED_LOGINS_EXPIRES_IN, FAILED_LOGINS_COUNT
from core.srv.db.mongodb import engine
from core.srv.func.func import get_user, get_user_legitim
from core.srv.services.security.token import (create_access_token, create_refresh_token, decode_token)
from core.srv.api.sms import get_info_sms
from .models import User, Phone
from ..containers import containers
from core.srv.services.security.exceptions import SecurityExceedingLimitLoginException
from ..user_managers.user_services_managers import UserServiceManager
from core.srv.services.client_1c.containers import Client1cContainer

router = APIRouter()

# ToDo Необходимо все роуты заявязать на зависимость от сервиса. В серисе будет клиент 1С
client1c = Client1cContainer().service()


async def user_get_services(user):
    await user.check_need_chk_legitimacy()
    services = []
    if user.need_chk_legitimacy is False:
        """
        Заполнение доступных сервисов
        """
        url = LKP_1C_URL + 'core/services/' + user.UUID
        result = await client1c.get(url)
        status_code = result.status_code
        if status_code and status_code >= 400:
            raise HTTPException(
                status_code=status_code, detail=json.loads(result.body).get('messages')
            )

        services_1C = json.loads(result.body)

        if services_1C.get('resultCode') == 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=services_1C['messages']
            )
        services = services_1C.get('data')
    return services


async def authorizate(user):
    if not user.UUID:
        user.UUID = 'db171404-b2f0-4928-a23c-f2ffba7593e0'
    services = await user_get_services(user)
    user_service_manager = UserServiceManager(user=user, new_services=services)
    await user_service_manager.get_started_with_services()

    """ 
    Заполнение списка поставщиков
    """
    url = LKP_1C_URL + 'core/user/suppliers/' + user.UUID
    result = await client1c.get(url)
    status_code = result.status_code
    if status_code and status_code >= 400:
        return result

    suppliers = json.loads(result.body)
    if suppliers['resultCode'] == 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=suppliers['messages']
        )

    user.suppliers = suppliers.get('data').get('suppliers')
    user.current_supplier = suppliers.get('data').get('currentSupplier')
    user.access_token = create_access_token(data={"username": user.login})
    user.refresh_token = create_refresh_token(data={"username": user.login})
    await engine.save(user)

    return user


@router.post("/login",
             responses={
                 200: {"model": AuthLoginSuccessResponseData, "description": "Success authorization"},
                 400: {"model": ErrorResponseData, "description": "Authorization error"}
             })
async def login(request: Request, user: AuthLoginBody = Body(..., embed=True)):
    db_user = await engine.find_one(User, User.login == user.login)
    try:
        if not db_user or not await containers['security'].login_service().verify_password(
                request.client.host,
                login,
                user.password,
                db_user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Неверный логин или пароль"
            )
    except SecurityExceedingLimitLoginException:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=f'Вы ввели неверный пароль {FAILED_LOGINS_COUNT} раз(а). '
                                                            f'Пожалуйста, попробуйте через '
                                                            f'{int(FAILED_LOGINS_EXPIRES_IN / 60)} минут.'
        )
    user_data = await authorizate(db_user)
    data = TokenData.create_from_user(user=user_data)
    return AuthLoginSuccessResponseData(data=data)


@router.post("/confirm_sms",
             responses={
                 200: {"model": ConfirmSmsSuccessResponseData, "description": "Success authorization"},
                 400: {"model": ErrorResponseData, "description": "Authorization error"}
             })
async def confirm_sms(response: Response,
                      body: ConfirmSmsBody = Body(...)):
    db_user = await engine.find_one(User, User.login == body.login)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Пользователь не найден"
        )
    try:
        await db_user.check_authorization_code(body.code)
        phone = Phone(body.phone)
        phone.is_valid_number()
    except HTTPException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=[e.detail])
    except NumberParseException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=["Введенные данные не похожи на номер телефона. "
                                           "Проверьте правильность введенных данных."])
    db_user.phone = phone.number
    db_user.code = None
    await engine.save(db_user)
    user_data = await authorizate(db_user)
    data = TokenData.create_from_user(user=user_data)

    return ConfirmSmsSuccessResponseData(data=data)


@router.get("/check_form/{login}",
            responses={
                200: {"model": CheckFormSuccessResponseData, "description": "Success found user"},
                400: {"model": ErrorResponseData, "description": "Found user error"}
            })
async def check_form(login: str):
    db_user = await engine.find_one(User, User.login == login)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Пользователь не найден"
        )
    data = ProfileData.create_from_user(user=db_user)

    return CheckFormSuccessResponseData(data=data)


@router.post("/sms",
             responses={
                 200: {"model": AuthBySmsSuccessResponseData, "description": "Sms was sent successfully"},
                 400: {"model": ErrorResponseData, "description": "Sms sent error"}
             })
async def sendsms(response: Response, background_tasks: BackgroundTasks, body: AuthBySmsBody = Body(...)):
    try:
        phone = Phone(body.phone)
        db_user = await engine.find_one(User, User.login == body.login)
        if not db_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Пользователь не найден")
        phone.is_valid_number()
    except HTTPException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=[e.detail])
    except NumberParseException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=["Введенные данные не похожи на номер телефона. "
                                           "Проверьте правильность введенных данных."])

    await db_user.send_code(background_tasks, phone.number)
    data = AuthUserData.create_from_user(user=db_user)

    return AuthBySmsSuccessResponseData(messages=["Сообщение отправлено"],
                                        data=data)


@router.get('/sms_result/{login}/{phone}',
            responses={
                200: {"model": SmsResultSuccessResponseData, "description": "Sms was sent successfully"},
                400: {"model": ErrorResponseData, "description": "Sms sent error"}
            })
async def sms_sended_result(request: Request, login, phone):
    user = await engine.find_one(User, User.login == login)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Пользователь не найден")

    info_sms = await get_info_sms(phone=phone, code=user.code)
    if info_sms:
        await engine.delete(info_sms)
        if not info_sms.sended:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=info_sms.text)
        else:
            return SmsResultSuccessResponseData(data=info_sms)

    else:
        return SmsResultSuccessResponseData(data=SmsResultData())


@router.get("/logout",
            responses={
                200: {"model": SuccessResponseData, "description": "Success logout"},
                400: {"model": ErrorResponseData, "description": "Logout error"}
            })
async def logout(request: Request):
    user = await get_user(request)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный токен")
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
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Не передан токен")

    try:
        decode_token(refresh_token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="token expired")
    except Exception:
        raise HTTPException(status_code=401, detail="invalid token")

    try:
        user = await engine.find_one(User, User.refresh_token == refresh_token)
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="unauthorized user")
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
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный токен")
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
    arr = []
    for i in body.legitimacy:
        arr.append({'id': i, 'datetime': dt})
    user.chk_legitimacy = user.chk_legitimacy + arr
    user.services = await user_get_services(user)
    user_service_manager = UserServiceManager(user=user, new_services=user.services)
    await user_service_manager.get_started_with_services()
    await engine.save(user)

    return SuccessResponseData()
