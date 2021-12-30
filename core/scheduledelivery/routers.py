from datetime import datetime
import json

from fastapi import APIRouter, Response, Body, Request

from core.srv.config import LKP_1C_URL
from core.srv.func.func import request_to_1c, body_post_to_1c
from core.scheduledelivery.schemas.responses import ScheduleDeliverySuccessResponseData, \
    ScheduleDeliveryCondSuccessResponseData, ScheduleDeliveryApplicationsSuccessResponseData, \
    ScheduleDeliveryApplicationStatusSuccessResponseData, ScheduleDeliveryApplicationFromSuccessResponseData, \
    ScheduleDeliveryApplicationSendingSuccessResponseData, ScheduleDeliveryApplicationPeriodicitySuccessResponseData
from core.scheduledelivery.schemas.body import ScheduleDeliveryApplicationBody, ScheduleDeliverySendApplicationBody
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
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
    r = ScheduleDeliverySuccessResponseData(data=json.loads(result.body).get('data'))
    return r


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
    t=json.loads(result.body).get('data')
    t=[{'shop_list': [{'id': '01', 'value': 'Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)',
'city': {'id': '0001', 'value': 'Хабаровск'},
'format': {'id': 'Гипермаркет', 'value': 'Гипермаркет'}}, {'id': '02', 'value': 'Самбери 02 (ул.Морозова Павла Леонтьевича, 58, г. Хабаровск)',
'city': {'id': '0001', 'value': 'Хабаровск'}, 'format': {'id': 'Гипермаркет', 'value': 'Гипермаркет'}}],
'wares_groups': [{'id': 26, 'value': '230 ЧАЙ, КОФЕ, КАКАО'}, {'id': 14, 'value': '170 СЫР ПРИЛАВОК'}],
'producers': [{'id': 4072, 'value': 'B.V. Koninklijke Nederlandsche'}, {'id': 1259, 'value': '1С'}],
'temp_mode': [{'id': '00000000-0000-0000-0000-000000000000', 'value': ''}],
 'periodicity': 'раз в 2 недели',
 'periodicity_value': {'number':10, 'even': 2},

 'weekends_order': 'Вс', 'time_order': '12:00:00', 'sending': {'id': '003', 'value': 'Через транспортную компанию'}, 'count_days_delivery': 0, 'day_delivery': 'Вт, Чт', 'weekends_delivery': 'Сб, Вс'}]
    return ScheduleDeliveryCondSuccessResponseData(data=t)


@router.get("/applications/{supplier_id}/{date_from}/{date_to}/{shops}/{status}/{from_name}",
            responses={
                200: {"model": ScheduleDeliveryApplicationsSuccessResponseData,
                      "description": "Success api schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
            })
async def api_schedule_delivery_applications(response: Response, supplier_id, date_from, date_to, shops, status, from_name):
    """
    Получает заявки на изменения условий графика доставки поставщика
    """
    # url = f"{LKP_1C_URL}schedule_delivery/supplier/applications/{supplier_id}/{date_from}/{date_to}/{shops}/{status}/{from_name}"
    # result = await request_to_1c(url)
    # if result.status_code and result.status_code >= 400:
    #     response.status_code = result.status_code
    #     return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    t = [{"id":"1", "name": "Заявка1", "date": "2021-12-09", "status": {"id": "0", "value": "без статуса"},
          "from_name": {"id": "0", "value": "Рога"},
          "comment": "testx"},
         {"id":"2","name": "Заявка1", "date": "2021-12-09", "status": {"id": "1", "value": "на согласовании"},
          "from_name": {"id": "0", "value": "Рога"},
          "comment": "testx"},
         {"id":"3","name": "Заявка1", "date": "2021-12-09", "status": {"id": "2", "value": "согласована"},
          "from_name": {"id": "0", "value": "Рога"},
          "comment": "testx"},
         {"id":"4","name": "Заявка1", "date": "2021-12-09", "status": {"id": "3", "value": "отклонена"},
          "from_name": {"id": "0", "value": "Рога"},
          "comment": "testx"},

         ]
    return ScheduleDeliveryApplicationsSuccessResponseData(data=t)


# return ScheduleDeliveryApplicationsSuccessResponseData(data=json.loads(result.body).get('data'))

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
    # url = f"{LKP_1C_URL}schedule_delivery/supplier/application_status"
    # result = await request_to_1c(url)
    # if result.status_code and result.status_code >= 400:
    #     response.status_code = result.status_code
    #     return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    t = [{"id": "0", "value": "без статуса"},
         {"id": "1", "value": "на согласовании"},
         {"id": "2", "value": "согласована"},
         {"id": "3", "value": "отклонена"}
         ]
    return ScheduleDeliveryApplicationStatusSuccessResponseData(data=t)
    # return ScheduleDeliveryApplicationStatusSuccessResponseData(data=json.loads(result.body).get('data'))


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
    # url = f"{LKP_1C_URL}schedule_delivery/supplier/application_from/{supplier_id}"
    # result = await request_to_1c(url)
    # if result.status_code and result.status_code >= 400:
    #     response.status_code = result.status_code
    #     return ErrorResponseData(messages=json.loads(result.body).get('messages'))

    t = [{"id": "0", "value": "Эйпитрейд"},
         {"id": "1", "value": "Невада"}
         ]
    return ScheduleDeliveryApplicationFromSuccessResponseData(data=t)
    # return ScheduleDeliveryApplicationFromSuccessResponseData(data=json.loads(result.body).get('data'))


@router.post("/application_add",
            responses={
                200: {"model": SuccessResponseData,
                      "description": "Success api add schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api add schedule delivery applications error"}
            })


async def api_schedule_delivery_application_add(response: Response,request: Request, app: ScheduleDeliveryApplicationBody = Body(..., embed=True)):
    """
    Сохраняет завявку на изменение графика (Но не отправляет её на согласование !)
    """
    try:
        url = f"{LKP_1C_URL}schedule_delivery/supplier/application_add"
        # content = await body_post_to_1c(url, app)
        # content = await request_post_to_1c(url, request)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])

    return SuccessResponseData()


@router.post("/application_send",
            responses={
                200: {"model": SuccessResponseData,
                      "description": "Success api send schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api send schedule delivery applications error"}
            })


async def api_schedule_delivery_application_send(response: Response,request: Request, app: ScheduleDeliverySendApplicationBody = Body(..., embed=True)):
    """
    Отправляет на согласование завявку на изменение графика
    """
    try:
        url = f"{LKP_1C_URL}schedule_delivery/supplier/application_send"
        # content = await body_post_to_1c(url, app)
        # content = await request_post_to_1c(url, request)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])

    return SuccessResponseData()


@router.get("/application_sending/{supplier_id}",
            responses={
                200: {"model": ScheduleDeliveryApplicationSendingSuccessResponseData,
                      "description": "Success api schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
            })
async def api_schedule_delivery_applications_sending(response: Response, supplier_id):
    """
    Получает способы отправки
    """
    url = f"{LKP_1C_URL}schedule_delivery/supplier/sending_methods/{supplier_id}"
    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))

    return ScheduleDeliveryApplicationSendingSuccessResponseData(data=json.loads(result.body).get('data'))
