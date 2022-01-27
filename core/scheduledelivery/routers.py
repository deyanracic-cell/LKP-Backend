from datetime import datetime
import json

from fastapi import APIRouter, Response, Body, Request

from core.srv.config import LKP_1C_URL
from core.srv.func.func import request_to_1c, request_post_to_1c_with_body
from core.scheduledelivery.schemas.responses import ScheduleDeliverySuccessResponseData, \
    ScheduleDeliveryCondSuccessResponseData, ScheduleDeliveryApplicationsSuccessResponseData, \
    ScheduleDeliveryApplicationStatusSuccessResponseData, ScheduleDeliveryApplicationFromSuccessResponseData, \
    ScheduleDeliveryAvailableSendingSuccessResponseData, ScheduleDeliveryApplicationPeriodicitySuccessResponseData, \
    ScheduleDeliveryApplicationConditionSuccessResponseData
from core.scheduledelivery.schemas.body import ScheduleDeliveryApplicationBody, ScheduleDeliverySendApplicationBody
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData, ResponseData
from starlette.exceptions import HTTPException

router = APIRouter()


@router.get("/comm/{supplier_id}/{date_from}/{date_to}/{shops}",
            responses={
                200: {"model": ScheduleDeliverySuccessResponseData, "description": "Success api schedule delivery"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery error"}
            })
async def api_schedule_delivery(response: Response, supplier_id, date_from, date_to, shops):
    """
    Получает график доставки поставщика
    """
    url = f'{LKP_1C_URL}schedule_delivery/supplier/operational_schedule/{supplier_id}/{date_from}/{date_to}/{shops}'
    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    data = json.loads(result.body).get('data')
    return ScheduleDeliverySuccessResponseData(data=data)


@router.get("/conditions/{supplier_id}/{shops}",
            responses={
                200: {"model": ScheduleDeliveryCondSuccessResponseData, "description": "Success api schedule delivery "
                                                                                       "conditions"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery conditions error"}
            })
async def api_schedule_delivery_conditions(response: Response, supplier_id, shops):
    """
    Получает условия графика доставки поставщика
    """
    current_date = datetime.now().date()
    url = f"{LKP_1C_URL}schedule_delivery/supplier/schedule_delivery_conditions/{supplier_id}/{current_date}/{shops}"
    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    data = json.loads(result.body).get('data')
    return ScheduleDeliveryCondSuccessResponseData(data=data)


@router.get("/applications/{supplier_id}/{date_from}/{date_to}/{shops}/{status}/{applicants}",
            responses={
                200: {"model": ScheduleDeliveryApplicationsSuccessResponseData,
                      "description": "Success api schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
            })
async def api_schedule_delivery_applications(response: Response, supplier_id, date_from, date_to, shops, status, applicants):
    """
    Получает заявки на изменения условий графика доставки поставщика
    """
    url = f"{LKP_1C_URL}schedule_delivery/applications/{supplier_id}/?date_from={date_from}&date_to={date_to}"
    if shops and shops != '':
        url += f"&shops={shops}"
    if status and status != 'None':
        url += f"&status={status}"
    if applicants and applicants != 'None':
        url += f"&applicants={applicants}"

    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    data = json.loads(result.body).get('data')
    return ScheduleDeliveryApplicationsSuccessResponseData(data=data)


@router.get("/application_info/{supplier_id}/{sd_application_id}",
            responses={
                200: {"model": ScheduleDeliveryApplicationsSuccessResponseData,
                      "description": "Success api schedule delivery application"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery application error"}
            })
async def api_schedule_delivery_application_info(response: Response, supplier_id, sd_application_id):
    """
    Получает заявку на изменения условий графика доставки поставщика
    """
    url = f"{LKP_1C_URL}schedule_delivery/applications/{supplier_id}/?sd_application_id={sd_application_id}"

    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    data = json.loads(result.body).get('data')
    # data =[{'id': '44c292c6-7a83-11ec-8138-005056911f200251', 'number': '000000014', 'date': '2022-01-21T16:27:56', 'status': {'id': 'creation', 'value': 'Формирование', 'editable': True}, 'applicant': {'id': 'a121fd56-6c85-451b-aac7-a43b911651f8', 'value': 'Новиков Никита'}, 'comment': 'тестирую обновление!!'}]
    return ScheduleDeliveryApplicationsSuccessResponseData(data=data)


@router.get("/application/{application_id}",
            responses={
                200: {"model": ScheduleDeliveryApplicationConditionSuccessResponseData,
                      "description": "Success api schedule delivery application"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery application error"}
            })
async def api_schedule_delivery_application(response: Response, application_id):
    """
    Получает текущие и новые данные условий поставок по заявке
    """
    url = f"{LKP_1C_URL}schedule_delivery/application/{application_id}"

    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    data = json.loads(result.body).get('data')
    return ScheduleDeliveryApplicationConditionSuccessResponseData(data=data)


@router.get("/application_status",
            responses={
                200: {"model": ScheduleDeliveryApplicationStatusSuccessResponseData,
                      "description": "Success api schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
            })
async def api_schedule_delivery_applications_status(response: Response):
    """
    Получает статусы заявок на изменения условий графика доставки поставщика
    """
    url = f"{LKP_1C_URL}core/application_statuses/schedule_delivery"
    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    return ScheduleDeliveryApplicationStatusSuccessResponseData(data=json.loads(result.body).get('data'))


@router.get("/application_from/{supplier_id}",
            responses={
                200: {"model": ScheduleDeliveryApplicationFromSuccessResponseData,
                      "description": "Success api schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
            })
async def api_schedule_delivery_applications_from(response: Response, supplier_id):
    """
    Получает список постановщиков заявок на изменения условий графика доставки поставщика
    """
    url = f"{LKP_1C_URL}schedule_delivery/applicants/{supplier_id}"
    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    return ScheduleDeliveryApplicationFromSuccessResponseData(data=json.loads(result.body).get('data'))


@router.post("/application_add",
            responses={
                200: {"model": ResponseData,
                      "description": "Success api add schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api add schedule delivery applications error"}
            })
async def api_schedule_delivery_application_add(response: Response,request: Request, app: ScheduleDeliveryApplicationBody = Body(..., embed=True)):
    """
    Сохраняет завявку на изменение графика (Но не отправляет её на согласование !)
    """
    try:
        url = f"{LKP_1C_URL}schedule_delivery/application_add"
        content = await request_post_to_1c_with_body(app.json(), url)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])

    return ResponseData(resultCode=content.get('error'),
                        messages=content.get('messages'),
                        data={'id': content.get('data')})


@router.post("/application_send",
             responses={
                200: {"model": ResponseData,
                      "description": "Success api send schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api send schedule delivery applications error"}
             })
async def api_schedule_delivery_application_send(response: Response,request: Request, app: ScheduleDeliverySendApplicationBody = Body(..., embed=True)):
    """
    Отправляет на согласование завявку на изменение графика
    """
    try:
        url = f"{LKP_1C_URL}schedule_delivery/application_send"
        content = await request_post_to_1c_with_body(app.json(), url)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])

    return ResponseData(resultCode=content.get('error'),
                        messages=content.get('messages'),
                        data={'id': app.sd_application_id})



@router.get("/available_sending/{supplier_id}",
            responses={
                200: {"model": ScheduleDeliveryAvailableSendingSuccessResponseData,
                      "description": "Success api schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
            })
async def api_schedule_delivery_available_sending(response: Response, supplier_id):
    """
    Получает способы отправки
    """
    url = f"{LKP_1C_URL}schedule_delivery/supplier/available_sending_methods/{supplier_id}"
    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))

    return ScheduleDeliveryAvailableSendingSuccessResponseData(data=json.loads(result.body).get('data'))
