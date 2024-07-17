from typing import Optional

from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Depends
from fastapi.params import Body, Path

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.containers import OutsourcingContainer
from core.api.apps.outsourcing.exceptions import OutsourcingException
from core.api.apps.outsourcing.schemas.body import OutsourcingAddPretensionBody, OutsourcingAttachmentsAdd
from core.api.apps.outsourcing.schemas.responses import PretensionsSuccessResponseData, IdSuccessResponseData, \
    ApplicationAttachmentsSuccessResponseData, OutsourcingPretensionInfoSuccessResponseData
from core.api.apps.outsourcing.services.v1.services import OutsourcingPretensionService
from core.base.schemas.responses import ErrorResponseData
from core.srv.dependencies import get_user

v1_0 = APIRouter()


@v1_0.get("/pretensions/{supplier_id}/{date_from}/{date_to}/{stores}", responses={
    200: {"model": PretensionsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_pretensions(supplier_id: str = Path(..., description="Код поставщика"),
                          date_from: Optional[str] = Path(..., description="Период с..."),
                          date_to: Optional[str] = Path(..., description="Период по..."),
                          stores: Optional[str] = Path(..., description="Список магазинов"),

                          service: OutsourcingPretensionService = Depends(
                              Provide[OutsourcingContainer.pretension_service])):
    """
    Получает претензии
    """
    try:
        data = await service.get_pretensions(supplier_id=supplier_id, stores=stores, date_from=date_from,
                                             date_to=date_to)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return PretensionsSuccessResponseData(data=data)


@v1_0.post("/pretensions/{supplier_id}", responses={
    200: {"model": PretensionsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def post_pretensions(supplier_id: str = Path(..., description="Код поставщика"),
                           body: OutsourcingAddPretensionBody = Body(...),
                           user: User = Depends(get_user),

                           service: OutsourcingPretensionService = Depends(
                               Provide[OutsourcingContainer.pretension_service])):
    """
    Сохраняет претензию
    """
    try:
        pretension = await service.add_pretension(supplier_id, body, user)
        if body.need_send_to_approve:
            await service.send_to_approve_pretension(pretension, user)
        data = await service.get_pretensions(supplier_id=supplier_id, pretension_guid=pretension)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return PretensionsSuccessResponseData(data=data)


@v1_0.get("/pretension/{pretension_id}", responses={
    200: {"model": OutsourcingPretensionInfoSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_pretension_info(pretension_id: str = Path(..., description="Идентификатор заявки"),
                              service: OutsourcingPretensionService = Depends(
                                  Provide[OutsourcingContainer.pretension_service])):
    """
    Получает полную информацию по претензии
    """
    try:
        data = await service.get_pretension_info(pretension_id)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return OutsourcingPretensionInfoSuccessResponseData(data=data)


@v1_0.get("/pretension/{application_id}/attachments", responses={
    200: {"model": ApplicationAttachmentsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_application_attachments(application_id: str = Path(..., description="Идентификатор заявки"),
                                      service: OutsourcingPretensionService = Depends(
                                          Provide[OutsourcingContainer.pretension_service])):
    """
    Получает список файлов, прикрепленных к заявке
    """
    try:
        data = await service.get_pretension_attachments(application_id)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationAttachmentsSuccessResponseData(data=data)


@v1_0.post("/pretension/{application_id}/attachments", responses={
    200: {"model": ApplicationAttachmentsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def post_application_attachment(application_id: str = Path(..., description="Идентификатор заявки"),
                                      body: OutsourcingAttachmentsAdd = Body(...),
                                      service: OutsourcingPretensionService = Depends(
                                          Provide[OutsourcingContainer.pretension_service])):
    """
    Прикрепляет файл к заявке
    """
    try:
        file = await service.post_pretension_attachment(application_id, body)
        data = await service.get_pretension_attachments(application_id, file)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationAttachmentsSuccessResponseData(data=data)


@v1_0.delete("/pretension/{application_id}/attachments/{attachment_id}", responses={
    200: {"model": IdSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def del_application_attachment(application_id: str = Path(..., description="Идентификатор заявки"),
                                     attachment_id: str = Path(..., description="Идентификатор заявки"),
                                     user: User = Depends(get_user),
                                     service: OutsourcingPretensionService = Depends(
                                         Provide[OutsourcingContainer.pretension_service])):
    """
    Удаляет файл
    """
    try:
        await service.del_pretension_attachment(application_id, attachment_id, user)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return IdSuccessResponseData(data={"id": attachment_id})
