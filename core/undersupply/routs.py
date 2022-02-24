from fastapi import Request
from datetime import date
from fastapi import APIRouter
from core.srv.config import LKP_1C_URL
from core.srv.services.client_1c.containers import Client1cContainer

router = APIRouter()

# ToDo Необходимо все роуты заявязать на зависимость от сервиса. В серисе будет клиент 1С
client1c = Client1cContainer().service()


@router.post("/excel/upload")
async def upload_undersupply_from_excel(request: Request):
    """
    Загрузить информацию о недопоставках из excel
    """
    url = LKP_1C_URL + 'undersupply/excel/'
    content = await client1c.post(url, (await request.body()).decode("utf-8"))

    return {'resultCode': content.get('error'),
            'messages': content.get('messages'),
            'data': []}


@router.get("/excel/supplier/{state}/{contr_code}/{shops_code}/{wares_code}/{order_code}/{order_date}")
async def save_undersupply_to_excel(state, contr_code, shops_code, wares_code, order_code, order_date):
    """
    Сохранить данные рабочего стола недопоставок(Менеджер)
    """
    url = LKP_1C_URL + f'undersupply/excel/supplier/{state}/{contr_code}/'
    flag_1_param = True
    if order_date and order_date != 'null':
        p = "?" if flag_1_param else "&"
        flag_1_param = False
        url += f"{p}orderDate={order_date}"

    if order_code and order_code != 'null':
        p = "?" if flag_1_param else "&"
        flag_1_param = False
        url += f"{p}orderNumber={order_code}"

    if wares_code and wares_code != 'null':
        p = "?" if flag_1_param else "&"
        flag_1_param = False
        url += f"{p}wares={wares_code}"

    if shops_code and shops_code != 'null':
        p = "?" if flag_1_param else "&"
        flag_1_param = False
        url += f"{p}shops={shops_code}"
    return await client1c.get(url)


@router.get("/reports/actual_service_level/{supplier_id}")
async def api_undersupply_table(supplier_id, start: date, end: date):
    """
    Возвращает данные отчета "Текущий уровень сервиса поставщика"
    # """

    url = f'{LKP_1C_URL}undersupply/reports/actual_service_level/{supplier_id}/{start}/{end}/'
    return await client1c.get(url)


@router.post("/order/status")
async def api_set_status(request: Request):
    """
    Поменять статус заказа
    """
    url = LKP_1C_URL + 'undersupply/order/status/'
    content = await client1c.post(url, (await request.body()).decode("utf-8"))

    return {'resultCode': content.get('error'),
            'messages': content.get('messages'),
            'data': []}


@router.post('/penalty/registry/supplier/confirm')
async def api_confirm_registry(request: Request):
    """
    Сформировать счет на оплату
    """
    url = LKP_1C_URL + 'undersupply/penalty/registry/supplier/confirm'
    content = await client1c.post(url, (await request.body()).decode("utf-8"))
    return {'resultCode': content.get('error'),
            'messages': content.get('messages'),
            'data': []}


@router.get("/penalty/information/supplier/{code}")
async def get_penalty(code):
    """
    Сформировать уведомление о штрафах поставщику
    """
    url = LKP_1C_URL + f'/undersupply/penalty/information/supplier/{code}'

    return await client1c.get(url)


@router.get("/penalty/registry/supplier/{contr_code}/{start}/{end}")
async def get_registry(contr_code, start, end):
    """
    Получить состав реестра штрафов поставщика
    """
    url = LKP_1C_URL + f'/undersupply/penalty/registry/supplier/{contr_code}/{start}/{end}'
    return await client1c.get(url)


@router.get("/reason/all")
async def api_reason_all():
    """
    Получить причину недопоставки
    """
    url = LKP_1C_URL + 'undersupply/reason/all/'
    return await client1c.get(url)


@router.get("/penalty/supplier/paymentoptions")
async def get_payment():
    """
    Получить значения перечисления "ВариантыОплатыШтрафа"
    """
    url = LKP_1C_URL + f'/undersupply/penalty/supplier/paymentOptions'
    return await client1c.get(url)


@router.post("/penalty/registry/supplier/save")
async def api_save_registry(request: Request):
    """
    Записать изменения формы реестра штрафов поставщика
    """
    url = LKP_1C_URL + 'undersupply/penalty/registry/supplier/save'
    content = await client1c.post(url, (await request.body()).decode("utf-8"))
    return {'resultCode': content.get('error'),
            'messages': content.get('messages'),
            'data': []}


@router.get("/operations/batch/parameters/{order_num}/{order_date}/{nom_code}/{state}/{arrive_date}/{"
            "start}/{end}")
async def api_undersupply_params(order_num, order_date, nom_code, state, arrive_date, start, end):
    """
    Получить параметры групповой операции
    """
    if start is not None and end is not None:
        url = f'{LKP_1C_URL}undersupply/operations/batch/parameters/{order_num}/{order_date}/{nom_code}/' \
              f'{state}/{arrive_date}/{start}/{end}/'
    else:
        url = f'{LKP_1C_URL}undersupply/operations/batch/parameters/{order_num}/{order_date}/{nom_code}/{state}/' \
              f'{arrive_date}/'
    return await client1c.get(url)


@router.get("/supplier/tablecomposition/{supplier_id}/{status}/{start}/{end}")
async def api_undersupply_table(supplier_id, status, start, end):
    """
    Получить состав таблицы рабочего стола поставщика
    """
    url = f'{LKP_1C_URL}undersupply/supplier/tableComposition/{supplier_id}/{status}/{start}/{end}/'
    return await client1c.get(url)
