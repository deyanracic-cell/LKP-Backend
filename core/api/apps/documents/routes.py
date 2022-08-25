from fastapi import APIRouter, Response, Depends
from fastapi.params import Security, Query
from core.base.schemas.responses import ErrorResponseData
from core.api.apps.documents.containers import DocumentsContainer
from core.api.apps.documents.exceptions import DocumentsException
from core.api.apps.documents.schemas.responses import DocumentResponseData
from core.api.apps.documents.service_v1 import DocumentsService
from core.srv.services.security.security import api_key_header
from dependency_injector.wiring import inject, Provide

v1_0 = APIRouter()


@v1_0.get("/{code}",
          responses={
              200: {"model": DocumentResponseData, "description": "Success found document"},
              400: {"model": ErrorResponseData, "description": "Found document error"}
          })
@inject
async def api_get_document(response: Response,
                           authorization: str = Security(api_key_header),
                           code: str = Query(None, description="Код документа"),
                           service: DocumentsService = Depends(
                               Provide[DocumentsContainer.documents_service])):
    """
    Получает документ
    """
    try:
        data = await service.get_document(code)
    except DocumentsException as e:
        return ErrorResponseData(messages=e.args)

    return DocumentResponseData(data=data)
