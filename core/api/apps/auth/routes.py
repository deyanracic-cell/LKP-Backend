from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Body, Depends, Path, Query, Request, Response
from phonenumbers import NumberParseException
from starlette import status
from starlette.background import BackgroundTasks
from starlette.exceptions import HTTPException

from core.api.apps.auth.containers import AuthContainer
from core.api.apps.auth.exceptions import (
    AuthException,
    CheckFormException,
    CheckSupplierException,
    FormSupplierException,
    PortalCheckException,
    RegistrationSupplierException,
    WaresGroupsException,
)
from core.api.apps.auth.models import User
from core.api.apps.auth.schemas.body import AuthBySmsBody, AuthLoginBody, ConfirmSmsBody, LegitimacyBody, RefreshBody
from core.api.apps.auth.schemas.data import Redirection1CData, TokenData
from core.api.apps.auth.schemas.responses import (
    AuthBySmsSuccessResponseData,
    AuthLoginSuccessResponseData,
    AuthMeSuccessResponseData,
    CheckFormSuccessResponseData,
    ConfirmSmsSuccessResponseData,
    Redirection1CSuccessResponseData,
    RefreshTokenSuccessResponseData,
    SmsResultSuccessResponseData,
)
from core.api.apps.auth.service_v1 import AuthService
from core.api.apps.form_supplier.containers import FormSupplierContainer
from core.api.apps.form_supplier.service_v1 import FormSupplierService
from core.api.apps.promo.containers import PromoContainer
from core.api.apps.promo.exceptions import PromoException
from core.api.apps.promo.schemas.responses import CitiesSuccessResponseData
from core.api.apps.promo.service_v1 import PromoService
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.srv.dependencies import get_user
from core.srv.func.func import get_user_legitim
from core.srv.services.security.containers import SecurityAppContainer
from core.srv.services.security.exceptions import TokenIsExpiredException
from core.srv.services.security.services.security import SecurityService
from core.srv.services.security.services.user_security import UserSecurityService

v1_0 = APIRouter()


@v1_0.get(
    "/test",
    responses={
        200: {"model": SuccessResponseData, "description": "Success test"},
        400: {"model": ErrorResponseData, "description": "Test error"},
    },
)
@inject
async def api_test(
    response: Response,
    request: Request,
    service: AuthService = Depends(Provide[AuthContainer.auth_service]),
    service_city: PromoService = Depends(Provide[PromoContainer.promo_service]),
):
    """
    Тестовый роут
    """
    # container = OrderHistoryTransferAppContainer()
    # order_history_transfer = container.transfer_service()
    # await order_history_transfer.import_order_history_in_db()
    # from core.api.apps.user_managers.user_managers import User1CApiManager
    #
    # create_service = User1CApiManager()
    # await create_service.update_access_group_user_in_1c()
    try:
        data = await service_city.get_cities()
    except PromoException as e:
        return ErrorResponseData(messages=e.args)

    return CitiesSuccessResponseData(data=data)


@v1_0.post(
    "/login",
    responses={
        200: {"model": AuthLoginSuccessResponseData, "description": "Success authorization"},
        400: {"model": ErrorResponseData, "description": "Authorization error"},
    },
)
@inject
async def api_login(
    response: Response,
    request: Request,
    user: AuthLoginBody = Body(..., embed=True),
    service: AuthService = Depends(Provide[AuthContainer.auth_service]),
):
    """
    Авторизация
    """
    try:
        data, db_user = await service.login(user, request.client.host)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except AuthException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    # Проверка работоспособности интеграций
    try:
        health_data = await service.health_check(user=db_user)
    except Exception as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=[f"Health check failed: {str(e)}"])

    if health_data.get("overall_status") != "ok":
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(data=health_data, messages=["Health check failed."])

    return AuthLoginSuccessResponseData(data=data)


@v1_0.post(
    "/confirm_sms",
    responses={
        200: {"model": ConfirmSmsSuccessResponseData, "description": "Success authorization"},
        400: {"model": ErrorResponseData, "description": "Authorization error"},
    },
)
@inject
async def api_confirm_sms(
    response: Response,
    body: ConfirmSmsBody = Body(...),
    service: AuthService = Depends(Provide[AuthContainer.auth_service]),
):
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


@v1_0.get(
    "/check_form/{login}",
    responses={
        200: {"model": CheckFormSuccessResponseData, "description": "Success found user"},
        400: {"model": ErrorResponseData, "description": "Found user error"},
    },
)
@inject
async def api_check_form(
    login: str = Path(..., description="Логин"), service: AuthService = Depends(Provide[AuthContainer.auth_service])
):
    """
    Получает пользователя по логину
    """
    try:
        data = await service.check_form(login=login, token="")
    except AuthException as e:
        return ErrorResponseData(messages=e.args)

    return CheckFormSuccessResponseData(data=data)


@v1_0.get(
    "/redirection1C",
    responses={
        200: {"model": Redirection1CSuccessResponseData, "description": "Success found user credentials"},
        400: {"model": ErrorResponseData, "description": "User not found error"},
    },
)
@inject
async def api_redirection_1c(
    response: Response,
    email: str = Query(..., description="User email"),
    company: int = Query(..., description="Company ID"),
    service: AuthService = Depends(Provide[AuthContainer.auth_service]),
):
    """
    Get user credentials for 1C redirection by email and company

    Password is retrieved from external CorPortal service
    """
    try:
        db_user, password = await service.get_user_for_1c(email=email, company=company)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])

    data = Redirection1CData.create_from_user_and_password(user=db_user, password=password)
    return Redirection1CSuccessResponseData(data=data)


@v1_0.post(
    "/sms",
    responses={
        200: {"model": AuthBySmsSuccessResponseData, "description": "Sms was sent successfully"},
        400: {"model": ErrorResponseData, "description": "Sms sent error"},
    },
)
@inject
async def api_send_sms(
    response: Response,
    background_tasks: BackgroundTasks,
    body: AuthBySmsBody = Body(...),
    service: AuthService = Depends(Provide[AuthContainer.auth_service]),
):
    """
    Отправка смс с кодом
    """
    try:
        await service.send_sms(body, background_tasks)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except NumberParseException:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(
            messages=["Введенные данные не похожи на номер телефона. " "Проверьте правильность введенных данных."]
        )
    except AuthException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return AuthBySmsSuccessResponseData(messages=["Сообщение отправлено"], data=None)


@v1_0.get(
    "/sms_result/{login}/{phone}",
    responses={
        200: {"model": SmsResultSuccessResponseData, "description": "Sms was sent successfully"},
        400: {"model": ErrorResponseData, "description": "Sms sent error"},
    },
)
@inject
async def api_sms_sended_result(
    login: str = Path(..., description="Логин"),
    phone: str = Path(..., description="Телефон"),
    service: AuthService = Depends(Provide[AuthContainer.auth_service]),
):
    """
    Получает результат отправки смс
    """
    try:
        data = await service.sms_sended_result(login, phone)
    except AuthException as e:
        return ErrorResponseData(messages=e.args)

    return SmsResultSuccessResponseData(data=data)


@v1_0.get(
    "/logout",
    responses={
        200: {"model": SuccessResponseData, "description": "Success logout"},
        400: {"model": ErrorResponseData, "description": "Logout error"},
    },
)
@inject
async def api_logout(
    request: Request,
    user: User = Depends(get_user),
    service: AuthService = Depends(Provide[AuthContainer.auth_service]),
):
    """
    Разлогин
    """
    try:
        await service.logout(user)
    except AuthException as e:
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()


@v1_0.post(
    "/tokenrefresh",
    responses={
        200: {"model": RefreshTokenSuccessResponseData, "description": "The token was successfully updated"},
        400: {"model": ErrorResponseData, "description": "Token update error"},
    },
)
@inject
async def api_refresh(
    body: RefreshBody = Body(...),
    user_security_service: UserSecurityService = Depends(Provide[SecurityAppContainer.user_security_service]),
):
    """
    Обновление токена:
    """
    refresh_token = body.refresh_token

    if not refresh_token:
        raise HTTPException(status_code=401, detail="Не передан токен")

    try:
        token_data = await user_security_service.create_token_data_by_refresh_token(refresh_token=refresh_token)
    except TokenIsExpiredException:
        raise HTTPException(status_code=401, detail="Истек срок действия refresh токена")
    except Exception:
        raise HTTPException(status_code=401, detail="Неверный токен")

    data = TokenData.from_security_service_token_data(token_data=token_data)

    return RefreshTokenSuccessResponseData(data=data)


@v1_0.get(
    "/me",
    responses={
        200: {"model": AuthMeSuccessResponseData, "description": "Success authorization"},
        400: {"model": ErrorResponseData, "description": "Authorization error"},
    },
)
@inject
async def api_me(
    request: Request,
    user: User = Depends(get_user),
    security_service: SecurityService = Depends(Provide[SecurityAppContainer.security_service]),
    form_service: FormSupplierService = Depends(Provide[FormSupplierContainer.form_supplier_service]),
    service: AuthService = Depends(Provide[AuthContainer.auth_service]),
):
    """
    Обновление инфы по пользователю
    """
    try:

        token = security_service.get_full_token_by_request_headers(request)
        user_legitim = await get_user_legitim(user)
        data = await service.me(user=user_legitim, token=token)
        if data.questionnaire_required:
            form = await form_service.get_active_form(user.login, None)
            if form is None:
                # еще нет анкеты, нужно заполнить
                data.questionnaire_can_edit = True
            else:
                data.questionnaire_can_edit = form_service.can_edit_form(form)
    except AuthException as e:
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        raise HTTPException(status_code=401, detail="неавторизованный пользователь: " + str(e))

    return AuthMeSuccessResponseData(data=data)


@v1_0.post(
    "/send_legitimacy",
    responses={
        200: {"model": SuccessResponseData, "description": "The legitimacy was successfully updated"},
        400: {"model": ErrorResponseData, "description": "Legitimacy update error"},
    },
)
@inject
async def api_send_legitimacy(
    response: Response,
    request: Request,
    body: LegitimacyBody = Body(...),
    user: User = Depends(get_user),
    service: AuthService = Depends(Provide[AuthContainer.auth_service]),
):
    """
    Подтверждение легитимность
    """
    try:
        await service.send_legitimacy(body, user)
    except AuthException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Failed to add data: {e}")

    return SuccessResponseData()


@v1_0.get(
    "/checkPortal",
    responses={
        200: {"model": SuccessResponseData, "description": "Портал Битрикс доступен"},
        400: {"model": ErrorResponseData, "description": "Портал Битрикс недоступен"},
    },
)
@inject
async def api_check_portal(
    response: Response,
    service: AuthService = Depends(Provide[AuthContainer.auth_service]),
):
    """
    Проверка доступности Bitrix портала
    """
    try:
        await service.check_portal()
        return SuccessResponseData(messages=["Портал Битрикс доступен"])
    except (
        WaresGroupsException,
        RegistrationSupplierException,
        FormSupplierException,
        CheckSupplierException,
        CheckFormException,
        PortalCheckException,
    ) as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=[str(e)])
    except AuthException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        response.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        return ErrorResponseData(messages=[f"Портал Битрикс недоступен. Неожиданная ошибка: {str(e)}"])
