from fastapi import APIRouter, Request
from core.srv.config import HEADERS, LKP_1C_URL
from core.srv.func.func import get_user, request_to_1c, request_post_to_1c

router = APIRouter()


@router.get("/core/user/segments1/")
async def api_segments1(request: Request):
    """
    Эндпоинт для доступа к сегментам из 1С
    """
    user = await get_user(request)
    url = f'{LKP_1C_URL}core/user/segments/{user.UUID}'
    return request_to_1c(url)


@router.post("/undersupply/order/status")
async def api_set_status(request: Request):
    """
    Поменять статус заказа
    """
    url = LKP_1C_URL + 'undersupply/order/status/'
    content = await request_post_to_1c(url, request)

    return {'resultCode': content.get('error'),
            'messages': content.get('messages'),
            'data': []}