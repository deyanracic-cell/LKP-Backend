from datetime import datetime
import json

from fastapi import APIRouter, Response, Body, Request

from core.srv.config import LKP_1C_URL
from core.srv.func.func import request_to_1c, body_post_to_1c
from core.scheduledelivery.schemas.responses import ScheduleDeliverySuccessResponseData, \
    ScheduleDeliveryCondSuccessResponseData, ScheduleDeliveryApplicationsSuccessResponseData, \
    ScheduleDeliveryApplicationStatusSuccessResponseData, ScheduleDeliveryApplicationFromSuccessResponseData, \
    ScheduleDeliveryAvailableSendingSuccessResponseData, ScheduleDeliveryApplicationPeriodicitySuccessResponseData, \
    ScheduleDeliveryApplicationConditionSuccessResponseData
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

    # result = await request_to_1c(url)
    # if result.status_code and result.status_code >= 400:
    #     response.status_code = result.status_code
    #     return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    # data = json.loads(result.body).get('data')
    data = {
        "old_data": {'shop_list': [{'id': '01', 'value': 'Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)', 'city': {'id': '0001', 'value': 'Хабаровск'}, 'format': {'id': 'Гипермаркет', 'value': 'Гипермаркет'}}], 'wares_groups': [{'id': 57, 'value': '400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ'}], 'producers': [{'id': 4072, 'value': 'B.V. Koninklijke Nederlandsche'}], 'temp_mode': [], 'periodicity': {'value': 1, 'name': 'каждую неделю'}, 'weekends_order': 'Сб, Вс', 'time_order': '', 'sending': {'id': '002', 'value': 'Прямые отгрузки'}, 'count_days_delivery': 0, 'day_delivery': 'Пн, Ср', 'weekends_delivery': 'Сб, Вс'},
        "new_data": {'shop_list': [{'id': '12', 'value': 'Самбери 12 (ул.Димитрова, 14, г. Комсомольск-на-Амуре)', 'city': {'id': '', 'value': ''}, 'format': {'id': 'Гипермаркет', 'value': 'Гипермаркет'}}, {'id': '13', 'value': 'Самбери 13 (ул.Краснознаменная, 224, г. Уссурийск)', 'city': {'id': '', 'value': ''}, 'format': {'id': 'Гипермаркет', 'value': 'Гипермаркет'}}, {'id': '25', 'value': 'Самбери 25 (ул.Калинина, 8, г. Владивосток)', 'city': {'id': '', 'value': ''}, 'format': {'id': 'Гипермаркет', 'value': 'Гипермаркет'}}, {'id': '26', 'value': 'Самбери 26 (ул.Тенистая, 160, г. Благовещенск)', 'city': {'id': '', 'value': ''}, 'format': {'id': 'Гипермаркет', 'value': 'Гипермаркет'}}], 'wares_groups': [{'id': 57, 'value': '400 СРЕДСТВА ЛИЧНОЙ ГИГИЕНЫ'}, {'id': 56, 'value': '395 СРЕДСТВА ПО УХОДУ ЗА ВОЛОСАМИ'}, {'id': 55, 'value': '390 КОСМЕТИЧЕСКИЕ СРЕДСТВА'}, {'id': 52, 'value': '375 КАНЦЕЛЯРСКИЕ ТОВАРЫ И ТОВАРЫ ДЛЯ ПРАЗДНИКА'}, {'id': 51, 'value': '373 ТОВАРЫ ДЛЯ СПОРТА И ОТДЫХА НА ОТКРЫТОМ ВОЗДУХЕ'}, {'id': 46, 'value': '330 ТОВАРЫ ДЛЯ УБОРКИ И  ВАННОЙ КОМНАТЫ'}, {'id': 81, 'value': '327 БЫТОВАЯ ХИМИЯ ДЛЯ ДОМА'}, {'id': 84, 'value': '345 ТОВАРЫ ДЛЯ МЕЛКОГО РЕМОНТА'}, {'id': 45, 'value': '325 СРЕДСТВА ДЛЯ СТИРКИ И УХОДА ЗА БЕЛЬЕМ, ОДЕЖДОЙ И ОБУВЬЮ'}, {'id': 44, 'value': '320 ЭЛЕКТРОТОВАРЫ'}, {'id': 41, 'value': '305 ТОВАРЫ ДЛЯ АВТОЛЮБИТЕЛЕЙ'}, {'id': 38, 'value': '290 ПРЕДМЕТЫ УХОДА ЗА ДЕТЬМИ'}], 'producers': [{'id': 0, 'value': ''}], 'temp_mode': [], 'periodicity': {'value': 1, 'name': 'каждую неделю'}, 'weekends_order': 'Сб, Вс', 'time_order': '', 'sending': {'id': '', 'value': ''}, 'count_days_delivery': 0, 'day_delivery': 'Пн', 'weekends_delivery': 'Сб, Вс'},
        "application_id": "4545"
    }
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
                200: {"model": SuccessResponseData,
                      "description": "Success api add schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api add schedule delivery applications error"}
            })
async def api_schedule_delivery_application_add(response: Response,request: Request, app: ScheduleDeliveryApplicationBody = Body(..., embed=True)):
    """
    Сохраняет завявку на изменение графика (Но не отправляет её на согласование !)
    """
    try:
        url = f"{LKP_1C_URL}schedule_delivery/application_add"
        content = await body_post_to_1c(url, app)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])

    # return SuccessResponseData()
    return {'resultCode': content.get('error'),
            'messages': content.get('messages'),
            'data': content.get('data')}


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
