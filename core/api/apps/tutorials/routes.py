from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Request

from core.api.apps.tutorials.containers import TutorialsContainer
from core.api.apps.tutorials.exceptions import TutorialsException
from core.api.apps.tutorials.schemas.responses import TutorialsSuccessResponseData
from core.api.apps.tutorials.service_v1 import TutorialsService
from core.base.schemas.responses import ErrorResponseData

v1_0 = APIRouter()


@v1_0.get(
    "",
    responses={
        200: {"model": TutorialsSuccessResponseData, "description": "Success found banners"},
        400: {"model": ErrorResponseData, "description": "Found banners error"},
    },
)
@inject
async def api_tutorials(
    request: Request,
    service: TutorialsService = Depends(Provide[TutorialsContainer.tutorials_service]),
):
    try:
        data = await service.get_tutorials()
    except TutorialsException as e:
        return ErrorResponseData(messages=e.args)

    return TutorialsSuccessResponseData(data=data)
