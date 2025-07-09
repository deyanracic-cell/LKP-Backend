import asyncio
import time

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Body, Depends, Path, Query
from loguru import logger

from core.api.apps.auth.containers import AuthContainer
from core.api.apps.auth.service_v1 import AuthService
from core.api.apps.registration.containers import RegistrationContainer
from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.schemas.body import RegistrationPartnerBody
from core.api.apps.registration.schemas.responses import (
    BankInfoSuccessResponseData,
    CheckSupplierExistsResponseData,
    LegitimacySuccessResponseData,
    PartnerByInnSuccessResponseData,
    PartnerTypeSuccessResponseData,
    RegistrationResponseData,
    ServicesSuccessResponseData,
    WaresGroupSuccessResponseData,
)
from core.api.apps.registration.service_v1 import RegistrationService
from core.api.apps.user_managers.containers import UserManagersContainer
from core.api.apps.user_managers.schemas.responses import NewUserScheme
from core.api.apps.user_managers.service_v1 import UserManagersService
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.srv.security.security import get_password_hash, get_password_salt_hash

v1_0 = APIRouter()


@v1_0.get(
    "/partner_types",
    responses={
        200: {"model": PartnerTypeSuccessResponseData, "description": "Success found user"},
        400: {"model": ErrorResponseData, "description": "Found user error"},
    },
)
@inject
async def api_get_partner_types(
    service: RegistrationService = Depends(Provide[RegistrationContainer.registration_service]),
):
    """
    Получает типы компаний для регистрации
    """
    try:
        data = await service.get_partner_types()
    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)

    return PartnerTypeSuccessResponseData(data=data)


@v1_0.get(
    "/wares_groups",
    responses={
        200: {"model": WaresGroupSuccessResponseData, "description": "Success found user"},
        400: {"model": ErrorResponseData, "description": "Found user error"},
    },
)
@inject
async def api_get_wares_groups(
    service: RegistrationService = Depends(Provide[RegistrationContainer.registration_service]),
):
    """
    Получает группы товаров
    """
    try:
        data = await service.get_wares_groups()
    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        return ErrorResponseData(messages=[str(e)])

    return WaresGroupSuccessResponseData(data=data)


@v1_0.get(
    "/services",
    responses={
        200: {"model": ServicesSuccessResponseData, "description": "Success found user"},
        400: {"model": ErrorResponseData, "description": "Found user error"},
    },
)
@inject
async def api_get_services(service: RegistrationService = Depends(Provide[RegistrationContainer.registration_service])):
    """
    Получает список сервисов
    """
    try:
        data = await service.get_services()
    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)

    return ServicesSuccessResponseData(data=data)


@v1_0.get(
    "/info/inn/{inn}",
    responses={
        200: {"model": PartnerByInnSuccessResponseData, "description": "Success found user"},
        400: {"model": ErrorResponseData, "description": "Found user error"},
    },
)
@inject
async def api_get_partner_info_by_inn(
    inn: str = Path(..., description="ИНН"),
    service: RegistrationService = Depends(Provide[RegistrationContainer.registration_service]),
):
    """
    Получает инфо компании по инн
    """
    request_start = time.time()
    logger.info(f"Starting async request for INN: {inn}")

    try:
        # Увеличенный общий таймаут для API запроса
        data = await asyncio.wait_for(service.get_data_by_inn(inn), timeout=22.0)

        request_duration = time.time() - request_start
        logger.info(f"Request completed successfully for INN: {inn}, duration: {request_duration:.3f}s")

        return PartnerByInnSuccessResponseData(data=data)

    except asyncio.TimeoutError:
        request_duration = time.time() - request_start
        logger.error(f"API timeout for INN: {inn}, duration: {request_duration:.3f}s")
        return ErrorResponseData(messages=["Превышено время ожидания запроса"])
    except RegistrationException as e:
        request_duration = time.time() - request_start
        logger.error(f"RegistrationException for INN: {inn}, duration: {request_duration:.3f}s, messages: {e.args}")
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        request_duration = time.time() - request_start
        logger.error(f"Unexpected exception for INN: {inn}, duration: {request_duration:.3f}s, error: {str(e)}")
        logger.error(f"Exception type: {type(e).__name__}")
        return ErrorResponseData(messages=[f"Внутренняя ошибка сервера: {str(e)}"])


@v1_0.post(
    "/partner",
    responses={
        200: {"model": SuccessResponseData, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
    },
)
@inject
async def api_documents_check(
    body: RegistrationPartnerBody = Body(...),
    service: RegistrationService = Depends(Provide[RegistrationContainer.registration_service]),
    service_user: UserManagersService = Depends(Provide[UserManagersContainer.user_managers_service]),
    service_auth: AuthService = Depends(Provide[AuthContainer.auth_service]),
):
    """
    Регистрация партнера
    """

    try:
        if body.password is not None and body.password != "":
            body.hashed_password = get_password_salt_hash(body.password)
        response = await service.registration_partner(body)
        questionnaire_required = response.get("questionnaire", False)
        users_data = NewUserScheme(
            supplier_codes=[],
            email=body.email,
            password=get_password_hash(body.password),
            phone=body.phone,
            full_name=body.name,
            questionnaire_required=questionnaire_required,
            inn=body.inn,
            roles=["supplier_form"],
            type=body.type,
        )
        users = await service_user.create_users_handler([users_data])
        tokens = await service_auth.login_virtual(users[0].login)

    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)

    return RegistrationResponseData(data=response, tokens=tokens)


@v1_0.get(
    "/info/bank",
    responses={
        200: {"model": BankInfoSuccessResponseData, "description": "Успешно получена информация о банке"},
        400: {"model": ErrorResponseData, "description": "Ошибка при получении информации о банке"},
    },
)
@inject
async def api_get_bank_info(
    bic: str = Query(None, description="БИК банка"),
    inn: str = Query(None, description="ИНН банка"),
    service: RegistrationService = Depends(Provide[RegistrationContainer.registration_service]),
):
    """
    Получает информацию о банке по БИК или ИНН
    """
    if not bic and not inn:
        return ErrorResponseData(messages=["Необходимо указать БИК или ИНН банка"])
    try:
        bank_info = await service.get_bank_info(bic=bic, inn=inn)
        if not bank_info:
            return ErrorResponseData(messages=["Банк не найден"])
    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        return ErrorResponseData(messages=[str(e)])

    return BankInfoSuccessResponseData(data={"data": bank_info})


@v1_0.get(
    "/check_supplier",
    responses={
        200: {"model": CheckSupplierExistsResponseData, "description": "Успешно проверено существование поставщика"},
        400: {"model": ErrorResponseData, "description": "Ошибка при проверке существования поставщика"},
    },
)
@inject
async def api_check_supplier_exists(
    inn: str = Query(None, description="ИНН поставщика"),
    email: str = Query(None, description="Email поставщика"),
    phone: str = Query(None, description="Телефон поставщика"),
    service: RegistrationService = Depends(Provide[RegistrationContainer.registration_service]),
):
    """
    Проверяет существование поставщика по email или по ИНН и телефону
    """
    if not email and not (inn and phone):
        return ErrorResponseData(messages=["Необходимо указать email или ИНН и телефон поставщика"])

    try:
        result = await service.check_supplier_exists(inn=inn, email=email, phone=phone)
    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        return ErrorResponseData(messages=[str(e)])

    return CheckSupplierExistsResponseData(data=result)


@v1_0.get(
    "/legitimacy",
    responses={
        200: {"model": LegitimacySuccessResponseData, "description": "Успешно получен список легитимности"},
        400: {"model": ErrorResponseData, "description": "Ошибка при получении списка легитимности"},
    },
)
@inject
async def api_get_legitimacy_list(
    service: RegistrationService = Depends(Provide[RegistrationContainer.registration_service]),
):
    """
    Получает список активных элементов легитимности для регистрационной анкеты поставщика
    """
    try:
        data = await service.get_legitimacy_list()
    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        return ErrorResponseData(messages=[str(e)])

    return LegitimacySuccessResponseData(data=data)
