from fastapi import APIRouter, Response, Depends
from fastapi.params import Security
from core.base.schemas.responses import ErrorResponseData
from core.api.apps.instructions.containers import InstructionsContainer
from core.api.apps.instructions.exceptions import InstructionsException
from core.api.apps.instructions.schemas.responses import InstructionResponseData
from core.api.apps.instructions.service_v1 import InstructionsService
from core.srv.services.security.security import api_key_header
from dependency_injector.wiring import inject, Provide

v1_0 = APIRouter()


@v1_0.get("", responses={
    200: {"model": InstructionResponseData, "description": "Success found document"},
    400: {"model": ErrorResponseData, "description": "Found document error"}
})
@inject
async def api_get_instructions(response: Response,
                               authorization: str = Security(api_key_header),
                               service: InstructionsService = Depends(
                                   Provide[InstructionsContainer.instructions_service])):
    """
    Получает список инструкций
    """
    try:
        data = await service.get_instructions()
    except InstructionsException as e:
        return ErrorResponseData(messages=e.args)

    return InstructionResponseData(data=data)
