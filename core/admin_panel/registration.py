from fastapi import APIRouter, Request
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from core.api.apps.form_supplier.models import CommercialOfferFile
from core.srv.config import TEMPLATES_DIR, PREFIX_ADMIN
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get('/file_list')
async def files_get(request: Request):
    items = await engine.find(CommercialOfferFile)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("registration/file_list.html", {'request': request, 'files': items,
                                                                      'user_auth': user_auth})


@router.post('/file_list/{id}')
async def file_post(request: Request, id: str):
    form = await request.form()
    code = form.get('code')
    title = form.get('title')
    title_template = form.get('title_template')
    link_template = form.get('file_template')
    required = form.get('required')
    try:
        param = {'code': code}
        if id != 'new':
            param['_id'] = {'$ne': id}
        file_old = await engine.find_one(CommercialOfferFile, param)
        if file_old:
            raise HTTPException(400, detail=f'File {code} already exist')
        if id == 'new':
            file = CommercialOfferFile(code=code, title=title, title_template=title_template,
                                       link_template=link_template, required=required)
        else:
            file = await engine.find_one(CommercialOfferFile, CommercialOfferFile.code == id)
            if file is None:
                raise HTTPException(400, detail='File not found')
            # file.code = code
            file.title = title
            file.title_template = title_template
            file.link_template = link_template
            file.required = required
        await engine.save(file)

        return RedirectResponse(f'{PREFIX_ADMIN}/registration/file_list', status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to add data: {e}')


@router.get('/file_list/{id}')
async def file_get(request: Request, id: str):
    item = await engine.find_one(CommercialOfferFile, CommercialOfferFile.code == id)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("registration/file.html",
                                      {'request': request, 'data': item, 'user_auth': user_auth})


@router.get('/file-delete/{id}')
async def instruction_delete(request: Request, id: str):
    try:
        file = await engine.find_one(CommercialOfferFile, CommercialOfferFile.code == id)
        if file is None:
            raise HTTPException(400, detail='File not found')
        await engine.delete(file)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to instruction delete: {e}')

    return RedirectResponse(f'{PREFIX_ADMIN}/registration/file_list')
