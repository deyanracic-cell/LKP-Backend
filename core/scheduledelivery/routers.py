from datetime import datetime
import json

from fastapi import APIRouter, Response

from core.srv.config import LKP_1C_URL
from core.srv.func.func import request_to_1c
from core.scheduledelivery.schemas.responses import ScheduleDeliverySuccessResponseData, \
    ScheduleDeliveryCondSuccessResponseData, ScheduleDeliveryApplicationsSuccessResponseData, \
    ScheduleDeliveryApplicationStatusSuccessResponseData, ScheduleDeliveryApplicationFromSuccessResponseData
from core.base.schemas.responses import ErrorResponseData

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
    return ScheduleDeliveryCondSuccessResponseData(data=json.loads(result.body).get('data'))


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
    t = [{"name": "Заявка1", "date": "2021-12-09", "status": {"id": "0", "value": "без статуса"},
          "from_name": {"id": "0", "value": "Рога"},
          "comment": "testx"},
         {"name": "Заявка1", "date": "2021-12-09", "status": {"id": "1", "value": "на согласовании"},
          "from_name": {"id": "0", "value": "Рога"},
          "comment": "testx"},
         {"name": "Заявка1", "date": "2021-12-09", "status": {"id": "2", "value": "согласована"},
          "from_name": {"id": "0", "value": "Рога"},
          "comment": "testx"},
         {"name": "Заявка1", "date": "2021-12-09", "status": {"id": "3", "value": "отклонена"},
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
    Получает заявки на изменения условий графика доставки поставщика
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
    Получает заявки на изменения условий графика доставки поставщика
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
