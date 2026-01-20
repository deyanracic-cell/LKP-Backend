import logging

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends

from core.api.apps.politics.containers import PoliticsContainer
from core.api.apps.politics.exceptions import PoliticsException
from core.api.apps.politics.schemas.responses import PoliticsResponseData
from core.api.apps.politics.service_v1 import PoliticsService
from core.base.schemas.responses import ErrorResponseData

logger = logging.getLogger(__name__)

v1_0 = APIRouter()


@v1_0.get(
    "",
    responses={
        200: {"model": PoliticsResponseData, "description": "Успешно получен список политик"},
        400: {"model": ErrorResponseData, "description": "Ошибка при получении списка политик"},
    },
)
@inject
async def api_get_politics(
    service: PoliticsService = Depends(Provide[PoliticsContainer.politics_service]),
):
    """
    Получает список активных политик компании.
    """
    try:
        data = await service.get_politics()
    except PoliticsException as e:
        logger.error(f"Ошибка PoliticsException: {e.args}", exc_info=True)
        return ErrorResponseData(messages=e.args)
    except Exception as e:
        logger.error(f"Неожиданная ошибка в api_get_politics: {str(e)}", exc_info=True)
        return ErrorResponseData(messages=[str(e)])

    return PoliticsResponseData(data=data)
