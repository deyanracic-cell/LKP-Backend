from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Depends, Path, Body

from core.api.apps.comm.service_v1 import CommService
from core.api.apps.registration.containers import RegistrationContainer
from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.schemas.body import RegistrationPartnerBody
from core.api.apps.registration.schemas.responses import PartnerTypeSuccessResponseData, \
    PartnerByInnSuccessResponseData, WaresGroupSuccessResponseData, ServicesSuccessResponseData, \
    RegistrationResponseData, Check1CInnSuccessResponseData
from core.api.apps.registration.service_v1 import RegistrationService
from core.api.apps.user_managers.containers import UserManagersContainer
from core.api.apps.user_managers.schemas.responses import NewUserScheme
from core.api.apps.user_managers.service_v1 import UserManagersService
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.srv.security.security import get_password_salt_hash, get_password_hash
from core.api.apps.auth.service_v1 import AuthService
from core.api.apps.auth.containers import AuthContainer

v1_0 = APIRouter()


@v1_0.get("/partner_types",
          responses={
              200: {"model": PartnerTypeSuccessResponseData, "description": "Success found user"},
              400: {"model": ErrorResponseData, "description": "Found user error"}
          })
@inject
async def api_get_partner_types(
        service: RegistrationService = Depends(Provide[RegistrationContainer.registration_service])):
    """
    Получает типы компаний для регистрации
    """
    try:
        data = await service.get_partner_types()
    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)

    return PartnerTypeSuccessResponseData(data=data)


@v1_0.get("/wares_groups",
          responses={
              200: {"model": WaresGroupSuccessResponseData, "description": "Success found user"},
              400: {"model": ErrorResponseData, "description": "Found user error"}
          })
@inject
async def api_get_wares_groups(
    service: RegistrationResponseData = Depends(Provide[RegistrationContainer.registration_service])
):
    """
    Получает группы товаров
    """
    try:
        data = await service.get_wares_groups()
    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)

    return WaresGroupSuccessResponseData(data=data)


@v1_0.get("/services",
          responses={
              200: {"model": ServicesSuccessResponseData, "description": "Success found user"},
              400: {"model": ErrorResponseData, "description": "Found user error"}
          })
@inject
async def api_get_services(
        service: RegistrationService = Depends(Provide[RegistrationContainer.registration_service])):
    """
    Получает список сервисов
    """
    try:
        data = await service.get_services()
    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)

    return ServicesSuccessResponseData(data=data)


@v1_0.get("/info/inn/{inn}",
          responses={
              200: {"model": PartnerByInnSuccessResponseData, "description": "Success found user"},
              400: {"model": ErrorResponseData, "description": "Found user error"}
          })
@inject
async def api_get_partner_info_by_inn(inn: str = Path(..., description="ИНН"), service: RegistrationService = Depends(
    Provide[RegistrationContainer.registration_service])):
    """
    Получает инфо компании по инн
    """
    try:
        data = await service.get_data_by_inn(inn)
    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)

    return PartnerByInnSuccessResponseData(data=data)


@v1_0.get("/info/inn_1c/{inn}",
          responses={
              200: {"model": Check1CInnSuccessResponseData, "description": "Success found info"},
              400: {"model": ErrorResponseData, "description": "Found user error"}
          })
@inject
async def api_check_inn_1c(inn: str = Path(..., description="ИНН"), service: RegistrationService = Depends(
    Provide[RegistrationContainer.registration_service])):
    """
    Проверка на наличие поставщика в 1с
    """
    try:
        data = await service.check_inn_1c(inn)
    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)

    return Check1CInnSuccessResponseData(data=data)


@v1_0.post("/partner", responses={
    200: {"model": SuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
@inject
async def api_documents_check(body: RegistrationPartnerBody = Body(...),
                              service: RegistrationResponseData = Depends(
                                  Provide[RegistrationContainer.registration_service]),
                              service_user: UserManagersService = Depends(
                                  Provide[UserManagersContainer.user_managers_service]),
                              service_auth: AuthService = Depends(
                                  Provide[AuthContainer.auth_service])):
    """
    Регистрация партнера
    """

    try:
        if body.password is not None and body.password != '':
            body.hashed_password = get_password_salt_hash(body.password)
        response = await service.registration_partner(body)
        questionnaire_required = response.get("questionnaire", False)
        users_data = NewUserScheme(supplier_codes=[],
                                   email=body.email,
                                   password=get_password_hash(body.password),
                                   phone=body.phone,
                                   full_name=body.name,
                                   questionnaire_required=questionnaire_required,
                                   roles=['supplier_form'])
        users = await service_user.create_users_handler([users_data])
        tokens = await service_auth.login_virtual(users[0].login)

    except RegistrationException as e:
        return ErrorResponseData(messages=e.args)

    return RegistrationResponseData(data=response, tokens=tokens)
