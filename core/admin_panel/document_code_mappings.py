from fastapi import APIRouter, Request
from odmantic import ObjectId
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from core.api.apps.documents.models import DocumentCodeMapping
from core.srv.config import PREFIX_ADMIN, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get("/")
async def document_mappings_get(request: Request):
    """Получить список всех маппингов документов"""
    items = await engine.find(DocumentCodeMapping)
    user_auth = await get_item_user(request)

    # Группируем по типу организации для удобства
    mappings_by_type = {}
    for item in items:
        org_type = item.organization_type
        if org_type not in mappings_by_type:
            mappings_by_type[org_type] = []
        mappings_by_type[org_type].append(item)

    return templates.TemplateResponse(
        "document_mappings.html", {"request": request, "mappings_by_type": mappings_by_type, "user_auth": user_auth}
    )


@router.post("/{id}")
async def document_mapping_post(request: Request, id: str):
    """Сохранить или создать маппинг документа"""
    mapping = (
        await engine.find_one(DocumentCodeMapping, DocumentCodeMapping.id == ObjectId(id)) if id != "new" else None
    )
    form = await request.form()

    document_name = form.get("document_name")
    web_code = form.get("web_code")
    sed_code = form.get("sed_code")
    organization_type = form.get("organization_type")

    try:
        if mapping is None:
            if id == "new":
                mapping = DocumentCodeMapping(
                    document_name=document_name,
                    web_code=int(web_code),
                    sed_code=int(sed_code),
                    organization_type=organization_type,
                )
            else:
                raise HTTPException(400, detail="Соответствие документа не найдено")
        else:
            # Обновляем существующий маппинг
            mapping.document_name = document_name
            mapping.web_code = int(web_code)
            mapping.sed_code = int(sed_code)
            mapping.organization_type = organization_type

        await engine.save(mapping)
        return RedirectResponse(f"{PREFIX_ADMIN}/document-mappings", status_code=303)

    except ValueError as e:
        raise HTTPException(400, detail=f"Неверные числовые значения: {e}")
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Ошибка сохранения данных: {e}")


@router.get("/{id}")
async def document_mapping_get(request: Request, id: str):
    """Получить маппинг для редактирования"""
    if id == "new":
        # Создание нового маппинга
        item = None
    else:
        item = await engine.find_one(DocumentCodeMapping, DocumentCodeMapping.id == ObjectId(id))

    user_auth = await get_item_user(request)
    organization_types = ["LEGAL", "INDIVIDUAL", "FARMING", "PERSON"]

    return templates.TemplateResponse(
        "document_mapping.html",
        {"request": request, "data": item, "user_auth": user_auth, "organization_types": organization_types},
    )


@router.get("/mapping-delete/{id}")
async def document_mapping_delete(request: Request, id: str):
    """Удалить маппинг документа"""
    try:
        mapping = await engine.find_one(DocumentCodeMapping, DocumentCodeMapping.id == ObjectId(id))
        if mapping is None:
            raise HTTPException(400, detail="Соответствие документа не найдено")
        await engine.delete(mapping)

    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f"Ошибка удаления маппинга: {e}")

    return RedirectResponse(f"{PREFIX_ADMIN}/document-mappings")
