import json

from fastapi import APIRouter, Response

from core.srv.config import LKP_1C_URL
from core.srv.func.func import request_to_1c
from core.scheduledelivery.schemas.responses import ScheduleDeliverySuccessResponseData, ScheduleDeliveryCondSuccessResponseData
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
    t = json.loads(result.body).get('data')
    t= [
{'id': '01', 'value': 'Самбери 01 (ул.Шкотова, 15А, г. Хабаровск)', 'city': {'id': '0001', 'value': 'Хабаровск'}, 'format': {'id': 'Гипермаркет', 'value': 'Гипермаркет'},
'schedule_delivery': [
	{'date': '2021-11-15',
	'props_data': [{
		'date_order': '2021-11-14',
		'time_order': '12:00:00',
		'sending': 'Магазин',
		'wares_groups': [{'id': 102241, 'value': '170 СЫР ПРИЛАВОК'},{'id': 171467, 'value': '147 ЯЙЦО'}],
		'producers': [{'id': 54, 'value':'Производитель 1'},{'id': 5254, 'value':'Производитель 2 '}]
    },{
		'date_order': '2021-11-14',
		'time_order': '12:00:00',
		'sending': 'Магазин',
		'wares_groups': [{'id': 102241, 'value': '170 СЫР ПРИЛАВОК'},{'id': 171467, 'value': '147 ЯЙЦО'}],
		'producers': [{'id': 54, 'value':'Производитель 1'},{'id': 5254, 'value':'Производитель 2 '}]
    }]
	 }
]}]
    r = ScheduleDeliverySuccessResponseData(data=t)
    return r


@router.get("/conditions/{supplier_id}/{date_from}/{date_to}/{shops}",
            responses={
                200: {"model": ScheduleDeliveryCondSuccessResponseData, "description": "Success api schedule delivery "
                                                                                       "conditions"},
                400: {"model": ErrorResponseData, "description": "Api schedule delivery conditions error"}
            })
async def api_schedule_delivery_conditions(response: Response, supplier_id, date_from, date_to, shops):
    """
    Получает условия графика доставки поставщика
    """
    url = f"{LKP_1C_URL}schedule_delivery/supplier/schedule_delivery_conditions/{supplier_id}/{date_from}/{shops}"
    result = await request_to_1c(url)
    if result.status_code and result.status_code >= 400:
        response.status_code = result.status_code
        return ErrorResponseData(messages=json.loads(result.body).get('messages'))
    return ScheduleDeliveryCondSuccessResponseData(data=json.loads(result.body).get('data'))
