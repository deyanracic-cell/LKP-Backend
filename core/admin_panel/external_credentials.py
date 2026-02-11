"""Роутер управления credentials внешних API (DaData, Diadoc)."""

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from loguru import logger
from odmantic import ObjectId, query

from core.base.models import ExternalCredentials
from core.srv.config import PREFIX_ADMIN, TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get("/external-credentials")
async def external_credentials_get(request: Request):
    """Страница управления credentials внешних API."""
    user_auth = await get_item_user(request)

    # Загружаем последнюю запись для формы
    latest_creds = await engine.find_one(ExternalCredentials, sort=query.desc(ExternalCredentials.updated_at))
    if not latest_creds:
        latest_creds = ExternalCredentials()

    # Загружаем все записи для таблицы истории
    all_creds = await engine.find(ExternalCredentials, sort=query.desc(ExternalCredentials.updated_at))

    return templates.TemplateResponse(
        "external_credentials.html",
        {
            "request": request,
            "user_auth": user_auth,
            "data": latest_creds,
            "history": all_creds,
            "SRV_PREFIX": PREFIX_ADMIN,
        },
    )


@router.post("/external-credentials")
async def external_credentials_post(request: Request):
    """Сохранение credentials внешних API (создание новой записи)."""
    user_auth = await get_item_user(request)
    form_data = await request.form()

    # Создаем новую запись (updated_at заполнится автоматически)
    creds = ExternalCredentials()
    creds.token_dadata = form_data.get("token_dadata", "").strip()
    creds.diadoc_client_id = form_data.get("diadoc_client_id", "").strip()
    creds.diadoc_login = form_data.get("diadoc_login", "").strip()
    creds.diadoc_password = form_data.get("diadoc_password", "").strip()
    creds.diadoc_my_box_id = form_data.get("diadoc_my_box_id", "").strip()

    await engine.save(creds)
    logger.info(f"Созданы новые credentials внешних API пользователем {user_auth.name}")

    return RedirectResponse(url=f"{PREFIX_ADMIN}/external-credentials", status_code=303)


@router.get("/external-credentials/delete/{cred_id}")
async def external_credentials_delete(request: Request, cred_id: str):
    """Удаление записи credentials."""
    user_auth = await get_item_user(request)

    try:
        obj_id = ObjectId(cred_id)
        creds = await engine.find_one(ExternalCredentials, ExternalCredentials.id == obj_id)
        if creds:
            await engine.delete(creds)
            logger.info(f"Удалена запись credentials {cred_id} пользователем {user_auth.name}")
    except Exception as e:
        logger.error(f"Ошибка удаления credentials {cred_id}: {str(e)}")

    return RedirectResponse(url=f"{PREFIX_ADMIN}/external-credentials", status_code=303)
