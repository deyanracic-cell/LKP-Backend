from datetime import date
from fastapi import APIRouter, Request
from starlette.responses import JSONResponse
from core.promo.models import PromoProposal
from core.srv.config import LKP_1C_URL
from core.srv.func.func import get_user
from core.srv.services.client_1c.containers import Client1cContainer

router = APIRouter()

# ToDo Необходимо все роуты заявязать на зависимость от сервиса. В серисе будет клиент 1С
client1c = Client1cContainer().service()


@router.get("/cells/avaible/{supplier_id}/{date_end}")
async def api_cells_avaible(supplier_id, date_end: date):
    """
    Получает настройки промо и доступные ячейки за месяц периода
    """
    url = f'{LKP_1C_URL}cells/avaible/{supplier_id}/{date_end}/'
    return await client1c.get(url)


@router.get("/cities")
async def api_cities(request: Request):
    """
    Получает города (группы магазинов)
    """
    url = f'{LKP_1C_URL}cities/'
    return await client1c.get(url)


@router.post("/proposal")
async def api_promo_proposal_new(request: Request, promo_proposal: PromoProposal):
    """
    Создание предложения на промо
    """
    user = await get_user(request)
    url = f'{LKP_1C_URL}promo/proposal/creating/{user.UUID}'
    content = await client1c.post(url, (await request.body()).decode("utf-8"))
    return JSONResponse(status_code=201,
                        content={'resultCode': content.get('error'),
                                 'messages': content.get('messages'),
                                 'data': content.get('data')})


@router.put("/proposal")
async def api_promo_proposal_put(request: Request, promo_proposal: PromoProposal):
    """
    Редактирование предложения на промо
    """
    user = await get_user(request)
    url = f'{LKP_1C_URL}promo/proposal/editing/{user.UUID}'
    content = await client1c.post(url, (await request.body()).decode("utf-8"))

    return JSONResponse(status_code=200)


@router.get("/proposal/{id}")
async def api_promo_proposal_get(request: Request, id: str):
    """
    Получает статус заявки
    """
    url = f'{LKP_1C_URL}promo/proporsal/status/{id}/'
    return await client1c.get(url)


@router.post("/proposal/approval")
async def api_promo_proposal_new(request: Request):
    """
    Отправка на согласование
    """
    user = await get_user(request)
    url = f'{LKP_1C_URL}promo/proposal/send_for_approval/{user.UUID}'
    content = await client1c.post(url, (await request.body()).decode("utf-8"))
    return JSONResponse(status_code=200, content={'resultCode': content.get('error'),
                                                  'messages': content.get('messages'),
                                                  'data': content.get('data')})


@router.get("/agreement/{id}")
async def api_promo_proposal_get(request: Request, id: str):
    """
    Получает статус заявки
    """
    url = f'{LKP_1C_URL}promo/agreement/{id}/'
    return await client1c.get(url)
