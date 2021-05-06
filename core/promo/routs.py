from fastapi import APIRouter, Request
from core.promo.models import PromoProposal
from core.srv.config import LKP_1C_URL
from core.srv.func.func import get_user, request_to_1c, request_post_to_1c
from datetime import date

router = APIRouter()


@router.get("/cells/avaible/{supplier_id}/{date_end}")
async def api_cells_avaible(supplier_id, date_end: date):
    """
    Получает настройки промо и доступные ячейки за месяц периода
    """
    url = f'{LKP_1C_URL}cells/avaible/{supplier_id}/{date_end}/'
    print(url)
    return request_to_1c(url)


@router.get("/cities")
async def api_cities(request: Request):
    """
    Получает города (группы магазинов)
    """
    url = f'{LKP_1C_URL}cities/'
    return request_to_1c(url)


@router.post("/proposal")
async def api_promo_proposal_new(request: Request, promo_proposal: PromoProposal):
    """
    Создание предложения на промо
    """

    user = await get_user(request)
    url = f'{LKP_1C_URL}promo/creatingProposal/{user.UUID}'
    # print(url)
    content = await request_post_to_1c(url, request)
    # print(content)
    return {'resultCode': content.get('resultCode'),
            'messages': content.get('messages'),
            'data': content.get('data')}


@router.put("/proposal")
async def api_promo_proposal(request: Request, promo_proposal: PromoProposal):
    """
    Редактирование предложения на промо
    """
    user = await get_user(request)
    url = f'{LKP_1C_URL}promo/creatingProposal/{user.UUID}' """Заменить на proposal/new   ????????/"""
    print(url)
    content = await request_post_to_1c(url, request)
    print(content)
    return {'resultCode': content.get('resultCode'),
            'messages': content.get('messages'),
            'data': content.get('data')}
