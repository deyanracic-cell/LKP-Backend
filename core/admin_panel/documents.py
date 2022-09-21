from fastapi import APIRouter, Request
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates
from core.api.apps.documents.models import Documents
from core.srv.config import TEMPLATES_DIR, PREFIX_ADMIN
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get('/')
async def documents_get(request: Request):
    items = await engine.find(Documents)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("documents.html", {'request': request,
                                                       'documents': items,
                                                       'user_auth': user_auth})


async def new_id():
    last_banners = await engine.find_one(Documents)
    if last_banners is None:
        return '1'
    else:
        return str(int(last_banners.id) + 1)


@router.post('/{id}')
async def document_post(request: Request, id: str):
    document = await engine.find_one(Documents, Documents.id == id)
    form = await request.form()
    # name = form.get('name')
    title = form.get('title')
    code = form.get('code')
    innerHTML = form.get('innerHTML')
    disabled = form.get('disabled')
    try:
        if document is None:
            if id == 'new':
                document = Documents(id=await new_id(), code=code, title=title)
            else:
                raise HTTPException(400, detail='Documents not found')

        # document.name = name
        document.title = title
        document.code = code
        document.innerHTML = innerHTML
        document.enabled = not disabled
        await engine.save(document)

        return RedirectResponse(f'{PREFIX_ADMIN}/documents', status_code=303)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to add data: {e}')


@router.get('/{id}')
async def document_get(request: Request, id: str):
    item = await engine.find_one(Documents, Documents.id == id)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("document.html", {'request': request,
                                                      'data': item,
                                                      'user_auth': user_auth})


@router.get('/document-delete/{id}')
async def document_delete(request: Request, id: str):
    try:
        document = await engine.find_one(Documents, Documents.id == id)
        if document is None:
            raise HTTPException(400, detail='Documents not found')
        await engine.delete(document)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to document delete: {e}')

    return RedirectResponse(f'{PREFIX_ADMIN}/documents')
