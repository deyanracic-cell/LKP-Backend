from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Depends, Path

from core.api.apps.registration.containers import RegistrationContainer
from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.schemas.responses import PartnerTypeSuccessResponseData, PartnerByInnSuccessResponseData
from core.api.apps.registration.service_v1 import RegistrationService
from core.base.schemas.responses import ErrorResponseData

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
