from datetime import date
import json

from fastapi import APIRouter, Request
from starlette.responses import JSONResponse
from fastapi import APIRouter, Body, Request, status

from core.promo.models import PromoProposal
from core.srv.config import LKP_1C_URL
from core.srv.func.func import get_user, request_post_to_1c, request_to_1c

from core.scheduledelivery.schemas.body import SupplierBody, ScheduleDeliveryBody
from core.scheduledelivery.schemas.responses import CitiesSuccessResponseData, AvailableShopsSuccessResponseData, \
    ScheduleDeliverySuccessResponseData, ScheduleDeliveryCondSuccessResponseData
from core.base.schemas.responses import SuccessResponseData, ErrorResponseData

router = APIRouter()

# Этот вынесла в com
# @router.get("/available_shops/{supplier_id}",
#             responses={
#                 200: {"model": AvailableShopsSuccessResponseData, "description": "Success api formats shops"},
#                 400: {"model": ErrorResponseData, "description": "Api formats shops error"}
#             })
# async def api_formats_shops(supplier_id):
# # async def api_formats_shops(supplier: SupplierBody):
#     """
#     Получает формат магазинов, список магазинов доступные поставщику
#     """
#     url = f'{LKP_1C_URL}core/supplier/available_shops/{supplier_id}'
#     result = await request_to_1c(url)
#     if result.status_code and result.status_code >= 400:
#         return ErrorResponseData(messages=[result.messages])
#     return AvailableShopsSuccessResponseData(data=json.loads(result.body).get('data'))


@router.get("/comm",
            responses={
                200: {"model": ScheduleDeliverySuccessResponseData, "description": "Success api schedule delivery"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery error"}
            })
async def api_schedule_delivery(body: ScheduleDeliveryBody = Body(..., embed=True)):
    """
    Получает график доставки поставщика
    """
    supplier_id = body.id
    url = f'{LKP_1C_URL}schedule_delivery/{supplier_id}/{body.date_from}/{body.date_to}/{body.shops}'
    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        return ErrorResponseData(messages=[result.messages])
    return ScheduleDeliverySuccessResponseData(data=json.loads(result.body).get('data'))


@router.get("/conditions",
            responses={
                200: {"model": ScheduleDeliveryCondSuccessResponseData, "description": "Success api schedule delivery "
                                                                                       "conditions"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery conditions error"}
            })
async def api_schedule_delivery_conditions(body: ScheduleDeliveryBody = Body(..., embed=True)):
    """
    Получает условия графика доставки поставщика
    """
    supplier_id = body.id
    url = f"{LKP_1C_URL}schedule_delivery_conditions/{supplier_id}/{body.date_from}/{body.date_to}/{body.shops}"
    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        return ErrorResponseData(messages=[result.messages])
    return ScheduleDeliveryCondSuccessResponseData(data=json.loads(result.body).get('data'))
