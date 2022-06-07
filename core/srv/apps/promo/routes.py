from typing import Optional
from fastapi import APIRouter, Response, Body, Request, Depends, status
from starlette.exceptions import HTTPException
from fastapi.params import Security, Query
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.srv.apps.promo.containers import PromoContainer
from core.srv.apps.promo.exceptions import PromoException
from core.srv.apps.promo.schemas.body import PromoProposalApproval, PromoProposalChange, PromoProposalCreate
from core.srv.apps.promo.schemas.responses import CellsAvailableSuccessResponseData, CitiesSuccessResponseData, \
    PromoProposalSuccessResponseData, PromoAgreementSuccessResponseData, PromoProposalApprovalSuccessResponseData, \
    PromoProposalCreateSuccessResponseData
from core.srv.apps.promo.service_v1 import PromoService
from core.srv.func.func import get_user
from core.srv.services.security.security import api_key_header
from dependency_injector.wiring import inject, Provide

v1_0 = APIRouter()


@v1_0.get("/cells/avaible/{supplier_id}/{date_to}", responses={
    200: {"model": CellsAvailableSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api api_cells_available error"},
})
@inject
async def api_cells_available(response: Response,
                              authorization: str = Security(api_key_header),
                              supplier_id: str = Query(None, description="Код поставщика"),
                              date_to: str = Query(None, description="Период по..."),
                              service: PromoService = Depends(Provide[PromoContainer.promo_service])):
    """
    Получает настройки промо и доступные ячейки за месяц периода
    """
    try:
        data = await service.get_cells_available(supplier_id, date_to)
    except PromoException as e:
        return ErrorResponseData(messages=e.args)

    return CellsAvailableSuccessResponseData(data=data)


@v1_0.get("/cities", responses={
    200: {"model": CitiesSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api api_cities error"},
})
@inject
async def api_cities(response: Response,
                     authorization: str = Security(api_key_header),
                     service: PromoService = Depends(Provide[PromoContainer.promo_service])):
    """
    Получает города (группы магазинов)
    """
    try:
        data = await service.get_cities()
    except PromoException as e:
        return ErrorResponseData(messages=e.args)

    return CitiesSuccessResponseData(data=data)


@v1_0.get("/proposal/{proposal_id}", responses={
    200: {"model": PromoProposalSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api api_promo_proposal_get error"},
})
@inject
async def api_promo_proposal_get(response: Response,
                                 authorization: str = Security(api_key_header),
                                 proposal_id: str = Query(None, description="Идентификатор заявки"),
                                 service: PromoService = Depends(Provide[PromoContainer.promo_service])):
    """
    Получает статус заявки
    """
    try:
        data = await service.get_promo_proposal(proposal_id)
    except PromoException as e:
        return ErrorResponseData(messages=e.args)

    return PromoProposalSuccessResponseData(data=data)


@v1_0.get("/agreement/{proposal_id}", responses={
    200: {"model": PromoAgreementSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api api_promo_agreement_get error"},
})
@inject
async def api_promo_agreement_get(response: Response,
                                  authorization: str = Security(api_key_header),
                                  proposal_id: str = Query(None, description="Идентификатор заявки"),
                                  service: PromoService = Depends(Provide[PromoContainer.promo_service])):
    """
    Получает статус заявки
    """
    try:
        data = await service.get_promo_agreement(proposal_id)
    except PromoException as e:
        return ErrorResponseData(messages=e.args)

    return PromoAgreementSuccessResponseData(data=data)


@v1_0.post("/proposal/approval",
           responses={
               200: {"model": SuccessResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api api_promo_proposal_approval error"}
           })
@inject
async def api_promo_proposal_approval(response: Response, request: Request,
                                      authorization: str = Security(api_key_header),
                                      body: PromoProposalApproval = Body(...),
                                      service: PromoService = Depends(Provide[PromoContainer.promo_service])):
    """
    Отправка на согласование
    """
    try:
        user = await get_user(request)
        data = await service.promo_proposal_approval(body, user.UUID)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except PromoException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return PromoProposalApprovalSuccessResponseData(data=data)


@v1_0.put("/proposal",
          responses={
               200: {"model": SuccessResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api api_promo_proposal_put error"}
           })
@inject
async def api_promo_proposal_put(response: Response, request: Request,
                                 authorization: str = Security(api_key_header),
                                 body: PromoProposalChange = Body(...),
                                 service: PromoService = Depends(Provide[PromoContainer.promo_service])):
    """
    Редактирование предложения на промо
    """
    try:
        user = await get_user(request)
        await service.promo_proposal_change(body, user.UUID)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except PromoException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()


@v1_0.post("/proposal",
           responses={
               200: {"model": PromoProposalCreateSuccessResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api api_promo_proposal_post error"}
           })
@inject
async def api_promo_proposal_post(response: Response, request: Request,
                                  authorization: str = Security(api_key_header),
                                  body: PromoProposalCreate = Body(...),
                                  service: PromoService = Depends(Provide[PromoContainer.promo_service])):
    """
    Создание предложения на промо
    """
    try:
        user = await get_user(request)
        data = await service.promo_proposal_create(body, user.UUID)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except PromoException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return PromoProposalCreateSuccessResponseData(data=data)
