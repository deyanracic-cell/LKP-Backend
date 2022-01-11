from fastapi import APIRouter, Body, Request
from odmantic import ObjectId

from core.banners.models import Banner
from core.srv.db.mongodb import engine

router = APIRouter()


@router.get('/')
async def banners():
    items = await engine.find(Banner, {'enabled': True}, sort=Banner.priority.asc())
    return {'resultCode': 0, 'messages': [], 'data': items}


@router.get('/{id}')
async def banner(request: Request, id: str):
    item = await engine.find_one(Banner, Banner.id == id)
    if item is None:
        return {'resultCode': 1, 'messages': [f'Баннер с ID {id} не определен'],
                'data': {}}

    return {'resultCode': 0, 'messages': [], 'data': item}


@router.post('/')
async def banners_save(banner: Banner):
    print(banner)
    await engine.save(banner)
    return {'resultCode': 0, 'messages': [], 'data': banner}
