from fastapi import APIRouter, Depends
from fastapi.params import Query
from core.base.schemas.responses import ErrorResponseData
from core.api.apps.banners.containers import BannersContainer
from core.api.apps.banners.exceptions import BannersException
from core.api.apps.banners.schemas.responses import BannersSuccessResponseData, BannerSuccessResponseData
from core.api.apps.banners.service_v1 import BannersService
from dependency_injector.wiring import inject, Provide

v1_0 = APIRouter()


@v1_0.get("", responses={
    200: {"model": BannersSuccessResponseData, "description": "Success found banners"},
    400: {"model": ErrorResponseData, "description": "Found banners error"}
})
@inject
async def api_banners(service: BannersService = Depends(
                          Provide[BannersContainer.banners_service])):
    """
    Получает список баннеров
    """
    try:
        data = await service.get_banners()
    except BannersException as e:
        return ErrorResponseData(messages=e.args)

    return BannersSuccessResponseData(data=data)


@v1_0.get("/{id}", responses={
    200: {"model": BannerSuccessResponseData, "description": "Success found banner"},
    400: {"model": ErrorResponseData, "description": "Found banner error"}
})
@inject
async def api_banners(id: str = Query(None, description="ID баннера"),

                      service: BannersService = Depends(
                          Provide[BannersContainer.banners_service])):
    """
    Получает баннер
    """
    try:
        data = await service.get_banner(id)
    except BannersException as e:
        return ErrorResponseData(messages=e.args)

    return BannerSuccessResponseData(data=data)



