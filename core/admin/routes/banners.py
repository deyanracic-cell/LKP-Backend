import os
from fastapi import APIRouter, Body, Request
from odmantic import ObjectId
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.status import HTTP_400_BAD_REQUEST
from starlette.templating import Jinja2Templates
from core.srv.config import ROOT_DIR
from core.srv.db.mongodb import engine
from core.banners.models import Banner

dir = os.path.join(str(ROOT_DIR), 'core', 'admin', 'static', 'templates')
templates = Jinja2Templates(directory=dir)
router = APIRouter()


@router.get('/')
async def banners_get(request: Request):
    items = await engine.find(Banner)
    return templates.TemplateResponse("banners.html", {'request': request,
                                                       'banners': items,
                                                       'user_name': 'Admin'})


async def new_id():
    last_banners = await engine.find_one(Banner, sort=Banner.id.desc())
    if last_banners is None:
        return 1
    else:
        return int(last_banners.id) + 1



@router.post('/{id}')
async def banner_post(request: Request, id: str):
    banner = await engine.find_one(Banner, Banner.id == id)
    form = await request.form()
    try:
        if banner is None:
            if id == 'new':
                form_d = form._dict
                banner = Banner(id=await new_id(),
                                name=form_d['name'],
                                file_name=form_d['file_name'])
            else:
                raise HTTPException(404, detail='banner not found')

        await engine.save(banner)

        return RedirectResponse('/admin/banners', status_code=303)
    except Exception as e:
        raise HTTPException(400, detail=str(e))


@router.get('/{id}')
async def banner_get(request: Request, id: str):
    item = await engine.find_one(Banner, Banner.id == id)
    return templates.TemplateResponse("banner.html", {'request': request,
                                                      'data': item,
                                                      'user_name': 'Admin'})


@router.delete('/{id}')
async def banners_delete(request: Request, id: str):
    try:
        banner = await engine.find_one(Banner, Banner.id == id)
        if banner is None:
            raise HTTPException(404, detail='banner not found')
        await engine.delete(banner)
    except Exception as e:
        raise HTTPException(400, detail=str(e))

    return RedirectResponse("/admin/banners")
