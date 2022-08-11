from typing import Optional

import jwt
from fastapi import APIRouter, Response, Request, Depends
from fastapi.params import Security, Query, Body
from phonenumbers import NumberParseException
from starlette import status
from starlette.background import BackgroundTasks
from starlette.exceptions import HTTPException

from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.api.apps.auth.containers import AuthContainer
from core.api.apps.auth.exceptions import AuthException
from core.api.apps.auth.schemas.body import AuthLoginBody, ConfirmSmsBody, AuthBySmsBody, RefreshBody, LegitimacyBody
from core.api.apps.auth.schemas.responses import AuthLoginSuccessResponseData, ConfirmSmsSuccessResponseData, \
    CheckFormSuccessResponseData, AuthBySmsSuccessResponseData, SmsResultSuccessResponseData, \
    RefreshTokenSuccessResponseData, AuthMeSuccessResponseData
from core.api.apps.auth.service_v1 import AuthService
from core.srv.func.func import get_user, get_user_legitim
from core.srv.services.client_1c.containers import Client1cContainer
from core.srv.services.client_1c.services.client_1c import Client1cService
from core.srv.services.kafka.containers import KafkaAppContainer
from core.srv.services.security.security import api_key_header
from dependency_injector.wiring import inject, Provide

from core.srv.services.tasks.containers import TasksContainer
from core.srv.services.tasks.services import TasksService
from core.srv.services.undersupply.services.transfer.containers import OrderHistoryTransferAppContainer
from odmantic import Model

v1_0 = APIRouter()


class DataTest(Model):
    test1: Optional[str]
    test2: Optional[bool]


@v1_0.get("/test",
          responses={
              200: {"model": SuccessResponseData, "description": "Success test"},
              400: {"model": ErrorResponseData, "description": "Test error"}
          })
@inject
async def api_test(response: Response, request: Request,
                   authorization: str = Security(api_key_header),
                   service: AuthService = Depends(Provide[AuthContainer.auth_service]),
                   tasks_service: TasksService = Depends(Provide[TasksContainer.service])):
    """
    Тестовый роут
    """
    container = OrderHistoryTransferAppContainer()
    # order_history_transfer = container.transfer_service()
    # await order_history_transfer.import_order_history_in_db()

    data = DataTest()
    data.test1='T E S T!'
    data.test2 = True

    await tasks_service.add('test', data=data)
    return SuccessResponseData(data={'OK!'})


@v1_0.post("/login",
           responses={
               200: {"model": AuthLoginSuccessResponseData, "description": "Success authorization"},
               400: {"model": ErrorResponseData, "description": "Authorization error"}
           })
@inject
async def api_login(response: Response, request: Request,
                    authorization: str = Security(api_key_header),
                    user: AuthLoginBody = Body(..., embed=True),
                    service: AuthService = Depends(Provide[AuthContainer.auth_service])):
    """
    Авторизация
    """
    try:
        data = await service.login(user, request.client.host)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except AuthException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return AuthLoginSuccessResponseData(data=data)


@v1_0.post("/confirm_sms",
           responses={
               200: {"model": ConfirmSmsSuccessResponseData, "description": "Success authorization"},
               400: {"model": ErrorResponseData, "description": "Authorization error"}
           })
@inject
async def api_confirm_sms(response: Response, request: Request,
                          authorization: str = Security(api_key_header),
                          body: ConfirmSmsBody = Body(...),
                          service: AuthService = Depends(Provide[AuthContainer.auth_service])):
    """
    Авторизация
    """
    try:
        data = await service.confirm_sms(body)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except AuthException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return ConfirmSmsSuccessResponseData(data=data)


@v1_0.get("/check_form/{login}",
          responses={
              200: {"model": CheckFormSuccessResponseData, "description": "Success found user"},
              400: {"model": ErrorResponseData, "description": "Found user error"}
          })
@inject
async def api_check_form(response: Response,
                         authorization: str = Security(api_key_header),
                         login: str = Query(None, description="Логин"),
                         service: AuthService = Depends(Provide[AuthContainer.auth_service])):
    """
    Получает пользователя по логину
    """
    try:
        data = await service.check_form(login)
    except AuthException as e:
        return ErrorResponseData(messages=e.args)

    return CheckFormSuccessResponseData(data=data)


@v1_0.post("/sms",
           responses={
               200: {"model": AuthBySmsSuccessResponseData, "description": "Sms was sent successfully"},
               400: {"model": ErrorResponseData, "description": "Sms sent error"}
           })
@inject
async def api_send_sms(response: Response, request: Request, background_tasks: BackgroundTasks,
                       authorization: str = Security(api_key_header),
                       body: AuthBySmsBody = Body(...),
                       service: AuthService = Depends(Provide[AuthContainer.auth_service])):
    """
    Отправка смс с кодом
    """
    try:
        data = await service.send_sms(body, background_tasks)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except NumberParseException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=["Введенные данные не похожи на номер телефона. "
                                           "Проверьте правильность введенных данных."])
    except AuthException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return AuthBySmsSuccessResponseData(messages=["Сообщение отправлено"], data=data)


@v1_0.get('/sms_result/{login}/{phone}',
          responses={
              200: {"model": SmsResultSuccessResponseData, "description": "Sms was sent successfully"},
              400: {"model": ErrorResponseData, "description": "Sms sent error"}
          })
@inject
async def api_sms_sended_result(response: Response,
                                authorization: str = Security(api_key_header),
                                login: str = Query(None, description="Логин"),
                                phone: str = Query(None, description="Телефон"),
                                service: AuthService = Depends(Provide[AuthContainer.auth_service])):
    """
    Получает результат отправки смс
    """
    try:
        data = await service.sms_sended_result(login, phone)
    except AuthException as e:
        return ErrorResponseData(messages=e.args)

    return SmsResultSuccessResponseData(data=data)


@v1_0.get("/logout",
          responses={
              200: {"model": SuccessResponseData, "description": "Success logout"},
              400: {"model": ErrorResponseData, "description": "Logout error"}
          })
@inject
async def api_logout(response: Response, request: Request,
                     authorization: str = Security(api_key_header),
                     service: AuthService = Depends(Provide[AuthContainer.auth_service])):
    """
    Разлогин
    """
    try:
        user = await get_user(request)
        data = await service.logout(user)
    except AuthException as e:
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()


@v1_0.post("/tokenrefresh",
           responses={
               200: {"model": RefreshTokenSuccessResponseData, "description": "The token was successfully updated"},
               400: {"model": ErrorResponseData, "description": "Token update error"}
           })
@inject
async def api_refresh(response: Response, request: Request, background_tasks: BackgroundTasks,
                      authorization: str = Security(api_key_header),
                      body: RefreshBody = Body(...),
                      service: AuthService = Depends(Provide[AuthContainer.auth_service])):
    """
    Получение новой пары токенов через refresh token
    """
    try:
        data = await service.refresh_token(body.refresh_token)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="token expired")
    except AuthException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)
    except AttributeError:
        raise HTTPException(status_code=401, detail="Неверный токен")
    except Exception:
        raise HTTPException(status_code=401, detail="invalid token")

    return RefreshTokenSuccessResponseData(data=data)


@v1_0.get("/me",
          responses={
              200: {"model": AuthMeSuccessResponseData, "description": "Success authorization"},
              400: {"model": ErrorResponseData, "description": "Authorization error"}
          })
@inject
async def api_me(response: Response, request: Request,
                 authorization: str = Security(api_key_header),
                 service: AuthService = Depends(Provide[AuthContainer.auth_service])):
    """
    Обновление инфы по пользователю
    """
    try:
        user = await get_user_legitim(request)
        data = await service.me(user)
    except AuthException as e:
        return ErrorResponseData(messages=e.args)

    return AuthMeSuccessResponseData(data=data)


@v1_0.post("/send_legitimacy",
           responses={
               200: {"model": SuccessResponseData, "description": "The legitimacy was successfully updated"},
               400: {"model": ErrorResponseData, "description": "Legitimacy update error"}
           })
@inject
async def api_send_legitimacy(response: Response, request: Request, background_tasks: BackgroundTasks,
                              authorization: str = Security(api_key_header),
                              body: LegitimacyBody = Body(...),
                              service: AuthService = Depends(Provide[AuthContainer.auth_service])):
    """
    Подтверждение легитимность
    """
    try:
        user = await get_user(request)
        data = await service.send_legitimacy(body, user)
    except AuthException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        raise HTTPException(status_code=401, detail=f'Failed to add data: {e}')

    return SuccessResponseData()
