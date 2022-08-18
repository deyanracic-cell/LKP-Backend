from fastapi import APIRouter, Request
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates
from odmantic import ObjectId
from datetime import datetime
from core.base.models import Legitimacy
from core.srv.config import TEMPLATES_DIR, PREFIX_ADMIN
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

from core.api.apps.auth.models import User


templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get('/')
async def legitimacy_get(request: Request):
    items = await engine.find(Legitimacy, sort=Legitimacy.priority.asc())
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("legitimacy.html", {'request': request,
                                                       'legitimacy': items,
                                                       'user_auth': user_auth})


@router.post('/{id}')
async def legitimacy_post(request: Request, id: str):
    form = await request.form()
    name = form.get('name')
    if id == 'new':
        legitimacy = Legitimacy(name=name, date = datetime.now())
    else:
        legitimacy = await engine.find_one(Legitimacy, Legitimacy.id == ObjectId(id))
    innerHTML = form.get('innerHTML')
    priority = form.get('priority')
    disabled = form.get('disabled')
    try:
        if legitimacy is None:
            raise HTTPException(400, detail='Legitimacy not found')

        legitimacy.name = name
        legitimacy.priority = priority
        legitimacy.innerHTML = innerHTML
        legitimacy.date = datetime.now()
        legitimacy.enabled = not disabled
        await engine.save(legitimacy)

        return RedirectResponse(f'{PREFIX_ADMIN}/legitimacy', status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=str(e))


@router.get('/{id}')
async def legitimacy_edit(request: Request, id: str):
    item = None
    if id != 'new':
        item = await engine.find_one(Legitimacy, Legitimacy.id == ObjectId(id))
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("legitimacy_edit.html", {'request': request,
                                                      'data': item,
                                                      'user_auth': user_auth})


@router.get('/legitimacy-delete/{id}')
async def legitimacy_delete(request: Request, id: str):
    try:
        legitimacy = await engine.find_one(Legitimacy, Legitimacy.id == ObjectId(id))
        if legitimacy is None:
            raise HTTPException(404, detail='Legitimacy not found')

        # Дальше костыль для обновления юзеров, у которых был
        collection = engine.get_collection(User)
        users = await collection.aggregate([
            {
                "$match": {
                    "chk_legitimacy.id": id
                }
            }
        ]).to_list(length=None)

        for user in users:
            user = User.parse_doc(user)
            for i in user.chk_legitimacy:
                if i['id'] == id:
                    user.chk_legitimacy.remove(i)
            await engine.save(user)
        await engine.delete(legitimacy)
    except Exception as e:
        raise HTTPException(400, detail=str(e))

    return RedirectResponse(f'{PREFIX_ADMIN}/legitimacy')
