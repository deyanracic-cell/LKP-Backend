import os

from fastapi import APIRouter, Request
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from core.banners.models import Banner
from core.srv.config import ROOT_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

dir = os.path.join(str(ROOT_DIR), 'static', 'admin', 'templates')
# dir = os.path.join(str(ROOT_DIR), 'core', 'admin', 'static', 'templates')
templates = Jinja2Templates(directory=dir)
router = APIRouter()


@router.get('/')
async def banners_get(request: Request):
    items = await engine.find(Banner, sort=Banner.priority.asc())
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("banners.html", {'request': request,
                                                       'banners': items,
                                                       'user_auth': user_auth})


async def new_id():
    last_banners = await engine.find_one(Banner, sort=Banner.id.desc())
    if last_banners is None:
        return '1'
    else:
        return str(int(last_banners.id) + 1)


@router.post('/{id}')
async def banner_post(request: Request, id: str):
    banner = await engine.find_one(Banner, Banner.id == id)
    form = await request.form()
    name = form.get('name')
    title = form.get('title')
    priority = form.get('priority')
    innerHTML = form.get('innerHTML')
    disabled = form.get('disabled')
    try:
        if banner is None:
            if id == 'new':
                banner = Banner(id=await new_id(), name= name, title = title)
            else:
                raise HTTPException(404, detail='banner not found')

        banner.name = name
        banner.title = title
        banner.priority = priority
        banner.innerHTML = innerHTML
        banner.enabled = not disabled
        await engine.save(banner)

        return RedirectResponse(f'/admin/banners', status_code=303)
    except Exception as e:
        raise HTTPException(400, detail=str(e))


@router.get('/{id}')
async def banner_get(request: Request, id: str):
    item = await engine.find_one(Banner, Banner.id == id)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("banner.html", {'request': request,
                                                      'data': item,
                                                      'user_auth': user_auth})


@router.get('/banner-delete/{id}')
async def banners_delete(request: Request, id: str):
    try:
        banner = await engine.find_one(Banner, Banner.id == id)
        if banner is None:
            raise HTTPException(404, detail='banner not found')
        await engine.delete(banner)
    except Exception as e:
        raise HTTPException(400, detail=str(e))

    return RedirectResponse(f'/admin/banners')
