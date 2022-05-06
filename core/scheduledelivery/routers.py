import json

from datetime import datetime
from fastapi import APIRouter, Response, Body, Request

from core.scheduledelivery.models import Settings
from core.srv.config import LKP_1C_URL
from core.scheduledelivery.schemas.responses import ScheduleDeliverySuccessResponseData, \
    ScheduleDeliveryCondSuccessResponseData, ScheduleDeliveryApplicationsSuccessResponseData, \
    ScheduleDeliveryApplicationStatusSuccessResponseData, ScheduleDeliveryApplicationFromSuccessResponseData, \
    ScheduleDeliveryAvailableSendingSuccessResponseData, ScheduleDeliveryApplicationPeriodicitySuccessResponseData, \
    ScheduleDeliveryApplicationConditionSuccessResponseData, ScheduleDeliveryApplicationsStatisticsSuccessResponseData, \
    ScheduleDeliverySettingsSuccessResponseData
from core.scheduledelivery.schemas.body import ScheduleDeliveryApplicationBody, ScheduleDeliverySendApplicationBody, \
    ScheduleDeliveryChgApprovalApplicationBody, ScheduleDeliverySettingsEditBody
from core.base.schemas.responses import ErrorResponseData, ResponseData, SuccessResponseData
from starlette.exceptions import HTTPException

from core.srv.db.mongodb import engine
from core.srv.services.client_1c.containers import Client1cContainer

router = APIRouter()

# ToDo Необходимо все роуты заявязать на зависимость от сервиса. В серисе будет клиент 1С
client1c = Client1cContainer().service()


@router.get("/comm/{supplier_id}/{date_from}/{date_to}/{stores}",
            responses={
                200: {"model": ScheduleDeliverySuccessResponseData, "description": "Success api schedule delivery"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery error"}
            })
async def api_schedule_delivery(response: Response, supplier_id, date_from, date_to, stores):
    """
    Получает график доставки поставщика
    """
    url = f'{LKP_1C_URL}schedule_delivery/supplier/operational_schedule/{supplier_id}/{date_from}/{date_to}/'
    if stores and stores != 'None':
        url += f"?stores={stores}"
    result = await client1c.get(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    data = json.loads(result.body).get('data')
    return ScheduleDeliverySuccessResponseData(data=data)


@router.get("/excel/comm/{supplier_id}/{date_from}/{date_to}/{stores}",
            responses={
                200: {"model": ScheduleDeliverySuccessResponseData, "description": "Success api schedule delivery"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery error"}
            })
async def excel_schedule_delivery(response: Response, supplier_id, date_from, date_to, stores):
    """
    Получает отчет excel график доставки поставщика
    """
    url = f'{LKP_1C_URL}schedule_delivery/supplier/operational_schedule/excel/{supplier_id}/{date_from}/{date_to}/'
    if stores and stores != 'None':
        url += f"?stores={stores}"
    return await client1c.get(url)


@router.get("/conditions/{login}/{supplier_id}/{stores}",
            responses={
                200: {"model": ScheduleDeliveryCondSuccessResponseData, "description": "Success api schedule delivery "
                                                                                       "conditions"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery conditions error"}
            })
async def api_schedule_delivery_conditions(response: Response, login, supplier_id, stores):
    """
    Получает условия графика доставки поставщика
    """
    current_date = datetime.now().date()
    settings = await engine.find_one(Settings, Settings.login == login)
    url = f"{LKP_1C_URL}schedule_delivery/supplier/schedule_delivery_conditions/{supplier_id}/{current_date}/" \
          f"?crash_by_region={settings.crash_by_region if settings else False}" \
          f"&crash_by_city={settings.crash_by_city if settings else False}"
    if stores and stores != 'None':
        url += f"&stores={stores}"
    result = await client1c.get(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    data = json.loads(result.body).get('data')
    return ScheduleDeliveryCondSuccessResponseData(data=data)


@router.get("/excel/conditions/{login}/{supplier_id}/{stores}",
            responses={
                200: {"model": ScheduleDeliveryCondSuccessResponseData, "description": "Success api schedule delivery "
                                                                                       "conditions"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery conditions error"}
            })
async def excel_schedule_delivery_conditions(response: Response, login, supplier_id, stores):
    """
    Получает отчет excel  условия графика доставки поставщика
    """
    current_date = datetime.now().date()
    settings = await engine.find_one(Settings, Settings.login == login)
    url = f'{LKP_1C_URL}schedule_delivery/supplier/schedule_delivery_conditions/excel/{supplier_id}/{current_date}/' \
          f"?crash_by_region={settings.crash_by_region if settings else False}" \
          f"&crash_by_city={settings.crash_by_city if settings else False}"
    if stores and stores != 'None':
        url += f"&stores={stores}"
    return await client1c.get(url)


@router.get("/applications/{supplier_id}/{user_uuid}/{date_from}/{date_to}/{stores}/{status}/{applicants}",
            responses={
                200: {"model": ScheduleDeliveryApplicationsSuccessResponseData,
                      "description": "Success api schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
            })
async def api_schedule_delivery_applications(response: Response, supplier_id, user_uuid, date_from, date_to, stores,
                                             status, applicants):
    """
    Получает заявки на изменения условий графика доставки поставщика
    """
    url = f"{LKP_1C_URL}schedule_delivery/applications/{supplier_id}/{user_uuid}/" \
          f"?date_from={date_from}&date_to={date_to}"
    if stores and stores != 'None':
        url += f"&stores={stores}"
    if status and status != 'None':
        url += f"&status={status}"
    if applicants and applicants != 'None':
        url += f"&applicants={applicants}"

    result = await client1c.get(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    data = json.loads(result.body).get('data')
    return ScheduleDeliveryApplicationsSuccessResponseData(data=data)


@router.get("/application_info/{supplier_id}/{user_uuid}/{sd_application_id}",
            responses={
                200: {"model": ScheduleDeliveryApplicationsSuccessResponseData,
                      "description": "Success api schedule delivery application"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery application error"}
            })
async def api_schedule_delivery_application_info(response: Response, supplier_id, user_uuid, sd_application_id):
    """
    Получает заявку на изменения условий графика доставки поставщика
    """
    url = f"{LKP_1C_URL}schedule_delivery/applications/{supplier_id}/{user_uuid}/?sd_application_id={sd_application_id}"

    result = await client1c.get(url)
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

    result = await client1c.get(url)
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
    result = await client1c.get(url)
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
    result = await client1c.get(url)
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
async def api_schedule_delivery_application_add(response: Response, request: Request,
                                                app: ScheduleDeliveryApplicationBody = Body(..., embed=True)):
    """
    Сохраняет завявку на изменение графика (Но не отправляет её на согласование !)
    """
    try:
        url = f"{LKP_1C_URL}schedule_delivery/application_add"
        content = await client1c.post(url, app.dict())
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
async def api_schedule_delivery_application_send(response: Response, request: Request,
                                                 app: ScheduleDeliverySendApplicationBody = Body(..., embed=True)):
    """
    Отправляет на согласование завявку на изменение графика
    """
    try:
        url = f"{LKP_1C_URL}schedule_delivery/application_send"
        content = await client1c.post(url, app.dict())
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
    result = await client1c.get(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))

    return ScheduleDeliveryAvailableSendingSuccessResponseData(data=json.loads(result.body).get('data'))


@router.post("/application_change_approval",
             responses={
                 200: {"model": ResponseData,
                       "description": "Success api change approval schedule application"},
                 400: {"model": ErrorResponseData, "description": "Api change approval schedule application error"}
             })
async def application_change_approval(response: Response,
                                      app: ScheduleDeliveryChgApprovalApplicationBody = Body(...,
                                                                                             embed=True)):
    """
    Изменяет статус согласования
    """
    try:
        url = f"{LKP_1C_URL}schedule_delivery/application_change_approval"
        content = await client1c.post(url, app.dict())
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])

    return ResponseData(resultCode=content.get('error'),
                        messages=content.get('messages'),
                        data={'id': app.sd_application_id})


@router.get("/applications/statistics/supplier/{supplier_id}",
            responses={
                200: {"model": ScheduleDeliveryApplicationsStatisticsSuccessResponseData,
                      "description": "Success api schedule delivery applications"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
            })
async def api_schedule_delivery_applications_statistics(response: Response, supplier_id):
    """
    Получает информацию по заявкам для виджета
    """
    url = f"{LKP_1C_URL}schedule_delivery/applications_statistics/{supplier_id}"
    result = await client1c.get(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    data = json.loads(result.body).get('data')
    return ScheduleDeliveryApplicationsStatisticsSuccessResponseData(data=data)


@router.post("/application_delete",
             responses={
                 200: {"model": ResponseData,
                       "description": "Success api change approval schedule application"},
                 400: {"model": ErrorResponseData, "description": "Api change approval schedule application error"}
             })
async def api_schedule_delivery_application_change_approval(response: Response,
                                                            app: ScheduleDeliverySendApplicationBody = Body(...,
                                                                                                            embed=True)):
    """
    Удаляет, если возможно, заявку
    """
    try:
        url = f"{LKP_1C_URL}schedule_delivery/application_delete"
        content = await client1c.put(url, app.dict())
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])

    return ResponseData(resultCode=content.get('error'),
                        messages=content.get('messages'),
                        data={'id': app.sd_application_id})


@router.get("/settings/{login}",
            responses={
                200: {"model": ScheduleDeliverySettingsSuccessResponseData,
                      "description": "Success api schedule delivery settings"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery settings error"}
            })
async def api_schedule_delivery_settings(response: Response, login):
    """
    Получает настройки пользователя
    """
    settings = await engine.find_one(Settings, Settings.login == login)
    return ScheduleDeliverySettingsSuccessResponseData(data=settings)


@router.post("/settings/edit",
             responses={
                 200: {"model": SuccessResponseData,
                       "description": "Success api send schedule delivery settings"},
                 400: {"model": ErrorResponseData, "description": "Api send schedule delivery settings error"}
             })
async def api_schedule_delivery_application_send(response: Response, request: Request,
                                                 body: ScheduleDeliverySettingsEditBody = Body(...)):
    """
    Сохраняет настройки пользователя
    """
    try:
        settings = Settings(login=body.login, crash_by_region=body.crash_by_region, crash_by_city=body.crash_by_city)
        await engine.save(settings)
    except Exception as e:
        return ErrorResponseData(messages=[f'Ошибка при сохранении настроек пользователя: {e}'])

    return SuccessResponseData()
