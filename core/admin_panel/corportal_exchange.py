"""Административная панель для просмотра логов обмена с CorePortal."""

from typing import Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from loguru import logger
from odmantic import query

from core.api.apps.auth.models import Role
from core.api.apps.corportal.models import CorePortalLog
from core.srv.config import TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


async def check_admin_role(request: Request):
    """Проверка роли администратора."""
    user = await get_item_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Не авторизован")

    user_roles = await engine.find(Role, Role.id.in_(user.roles))
    role_names = [r.name.lower() for r in user_roles]

    if "admin" not in role_names:
        raise HTTPException(status_code=403, detail="Требуется роль администратора")

    return user


@router.get("/corportal-exchange", response_class=HTMLResponse)
async def corportal_exchange_list(
    request: Request,
    status: Optional[str] = None,
    request_type: Optional[str] = None,
    user_email: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
):
    """Список истории обмена с CorePortal."""
    user = await check_admin_role(request)

    filters = {}
    if status:
        filters["status"] = status
    if request_type:
        filters["request_type"] = request_type
    if user_email:
        filters["user_email"] = {"$regex": user_email, "$options": "i"}

    total_logs = await engine.count(CorePortalLog, filters)

    skip = (page - 1) * page_size if page > 0 else 0
    total_pages = (total_logs + page_size - 1) // page_size

    logs = await engine.find(
        CorePortalLog,
        filters,
        skip=skip,
        limit=page_size,
        sort=query.desc(CorePortalLog.created_at),
    )

    return templates.TemplateResponse(
        "corportal_exchange.html",
        {
            "request": request,
            "logs": logs,
            "user_auth": user,
            "active_nav": "corportal_exchange",
            "total_logs": total_logs,
            "current_page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "filters": {
                "status": status or "",
                "request_type": request_type or "",
                "user_email": user_email or "",
            },
        },
    )


@router.get("/corportal-exchange/{log_id}", response_class=HTMLResponse)
async def corportal_exchange_detail(request: Request, log_id: str):
    """Детальная информация о записи лога."""
    user = await check_admin_role(request)

    try:
        from odmantic import ObjectId

        log_entry = await engine.find_one(CorePortalLog, CorePortalLog.id == ObjectId(log_id))

        if not log_entry:
            raise HTTPException(status_code=404, detail="Лог не найден")

        return templates.TemplateResponse(
            "corportal_exchange_detail.html",
            {
                "request": request,
                "log": log_entry,
                "user_auth": user,
                "active_nav": "corportal_exchange",
            },
        )
    except Exception as e:
        logger.error(f"Ошибка получения детального лога {log_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка загрузки данных: {str(e)}")
