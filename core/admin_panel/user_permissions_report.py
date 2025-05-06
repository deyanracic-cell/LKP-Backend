import re
from typing import Any, Dict, Optional

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from odmantic import ObjectId

from core.api.apps.auth.models import Permission, Role, Service, User
from core.srv.config import TEMPLATES_DIR
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get("/permissions_report")
async def permissions_report(
    request: Request,
    role_id: Optional[str] = None,
    service_name: Optional[str] = None,
    login: Optional[str] = None,
    name: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
    display_type: str = "permissions",
):
    """
    Отчет по правам пользователей в разрезе ролей/сервисов
    """
    permissions = await engine.find(Permission)
    roles = await engine.find(Role)
    services = await engine.find(Service)
    user_auth = await get_item_user(request)

    params = {}

    # Фильтры по логину и имени
    if login and login != "":
        logins = [login_item.strip() for login_item in login.split(",") if login_item.strip()]
        if len(logins) == 1:
            params["_id"] = {"$regex": re.escape(login), "$options": "i"}
        else:
            params["_id"] = {"$in": logins}

    if name and name != "":
        params["name"] = {"$regex": re.escape(name), "$options": "i"}

    # Подсчет общего количества пользователей
    users = await engine.find(User, params)

    # Счетчик всех подходящих записей для вычисления количества страниц
    total_users = len(users)

    skip = (page - 1) * page_size if page > 0 else 0
    limit = page_size

    # Применяем пагинацию к пользователям
    users_paginated = users[skip : skip + limit] if skip + limit <= len(users) else users[skip:]  # noqa E501

    # Фильтрация пользователей по роли
    filtered_users = users_paginated
    if role_id:
        role_id_obj = ObjectId(role_id)
        filtered_users = [user for user in filtered_users if role_id_obj in user.roles]

    # Фильтрация пользователей по сервису
    if service_name:
        filtered_users = [
            user
            for user in filtered_users
            if user.services
            and any(isinstance(service, dict) and service.get("name") == service_name for service in user.services)
        ]

    user_permissions_data = []

    # Создаем маппинг ролей для быстрого доступа
    all_roles = await engine.find(Role)
    role_map = {str(role.id): role for role in all_roles}

    for user in filtered_users:
        user_data = {
            "user": user,
            "permissions": {},
            "roles": [str(role_id) for role_id in user.roles] if user.roles else [],
            "services": [],
        }

        if user.services:
            if isinstance(user.services, list):
                for service in user.services:
                    if isinstance(service, dict) and "name" in service:
                        user_data["services"].append(service["name"])
                    elif hasattr(service, "name"):
                        user_data["services"].append(service.name)

        if display_type == "permissions":
            user_permission_ids = set()
            if user.roles:
                for role_id in user.roles:
                    role = role_map.get(str(role_id))
                    if role:
                        user_permission_ids.update(role.access)

            for permission in permissions:
                user_data["permissions"][str(permission.id)] = str(permission.id) in [
                    str(p_id) for p_id in user_permission_ids
                ]

        user_permissions_data.append(user_data)

    # Вычисляем количество страниц
    total_pages = (total_users + page_size - 1) // page_size

    return templates.TemplateResponse(
        "permissions_report.html",
        {
            "request": request,
            "users": users,
            "permissions": permissions,
            "roles": roles,
            "services": services,
            "user_permissions_data": user_permissions_data,
            "user_auth": user_auth,
            "active_nav": "permissions_report",
            "selected_role_id": role_id,
            "selected_service_name": service_name,
            "selected_display_type": display_type,  # Передаем выбранный тип отображения в шаблон
            "total_users": total_users,
            "current_page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "filters": {
                "login": login or "",
                "name": name or "",
            },
        },
    )


@router.post("/api/copy_services")
async def copy_services(request: Request, data: Dict[str, Any]):
    """
    Копирование сервисов от пользователя-донора к отфильтрованным пользователям
    Принимает логин пользователя-донора и параметры фильтрации целевых пользователей
    """
    # Проверяем права доступа (аутентификация) текущего пользователя
    user_auth = await get_item_user(request)
    if not user_auth:
        return JSONResponse(status_code=401, content={"detail": "Не авторизован"})

    donor_login = data.get("donor_login")
    filter_params = data.get("filter", {})

    if not donor_login:
        return JSONResponse(status_code=400, content={"detail": "Не указан логин пользователя-донора"})

    donor_user = await engine.find_one(User, {"_id": donor_login})
    if not donor_user:
        return JSONResponse(status_code=404, content={"detail": f"Пользователь с логином {donor_login} не найден"})

    if not donor_user.services:
        return JSONResponse(status_code=400, content={"detail": "У пользователя-донора нет сервисов для копирования"})

    params = {}

    # Фильтр по логину
    login_filter = filter_params.get("login")
    if login_filter and login_filter != "":
        logins = [login_item.strip() for login_item in login_filter.split(",") if login_item.strip()]
        if len(logins) == 1:
            params["_id"] = {"$regex": re.escape(login_filter), "$options": "i"}
        else:
            params["_id"] = {"$in": logins}

    # Фильтр по имени
    name_filter = filter_params.get("name")
    if name_filter and name_filter != "":
        params["name"] = {"$regex": re.escape(name_filter), "$options": "i"}

    target_users = await engine.find(User, params)

    # Дополнительная фильтрация по роли
    role_id = filter_params.get("role_id")
    if role_id and role_id != "":
        role_id_obj = ObjectId(role_id)
        target_users = [user for user in target_users if role_id_obj in user.roles]

    # Дополнительная фильтрация по сервису
    service_name = filter_params.get("service_name")
    if service_name and service_name != "":
        target_users = [
            user
            for user in target_users
            if user.services
            and any(isinstance(service, dict) and service.get("name") == service_name for service in user.services)
        ]

    # Исключаем пользователя-донора из списка целевых пользователей
    target_users = [user for user in target_users if user.login != donor_login]

    # Обновляем сервисы для каждого целевого пользователя
    updated_count = 0
    for user in target_users:
        user.services = donor_user.services
        await engine.save(user)
        updated_count += 1

    return {"status": "success", "updated_count": updated_count}


@router.post("/api/copy_roles")
async def copy_roles(request: Request, data: Dict[str, Any]):
    """
    Копирование ролей от пользователя-донора к отфильтрованным пользователям
    Принимает логин пользователя-донора и параметры фильтрации целевых пользователей
    """
    # Проверяем права доступа (аутентификация) текущего пользователя
    user_auth = await get_item_user(request)
    if not user_auth:
        return JSONResponse(status_code=401, content={"detail": "Не авторизован"})

    donor_login = data.get("donor_login")
    filter_params = data.get("filter", {})

    if not donor_login:
        return JSONResponse(status_code=400, content={"detail": "Не указан логин пользователя-донора"})

    # Получаем пользователя-донора
    donor_user = await engine.find_one(User, {"_id": donor_login})
    if not donor_user:
        return JSONResponse(status_code=404, content={"detail": f"Пользователь с логином {donor_login} не найден"})

    # Проверяем наличие ролей у донора
    if not donor_user.roles:
        return JSONResponse(status_code=400, content={"detail": "У пользователя-донора нет ролей для копирования"})

    params = {}

    # Фильтр по логину
    login_filter = filter_params.get("login")
    if login_filter and login_filter != "":
        logins = [login_item.strip() for login_item in login_filter.split(",") if login_item.strip()]
        if len(logins) == 1:
            params["_id"] = {"$regex": re.escape(login_filter), "$options": "i"}
        else:
            params["_id"] = {"$in": logins}

    # Фильтр по имени
    name_filter = filter_params.get("name")
    if name_filter and name_filter != "":
        params["name"] = {"$regex": re.escape(name_filter), "$options": "i"}

    target_users = await engine.find(User, params)

    # Дополнительная фильтрация по роли
    role_id = filter_params.get("role_id")
    if role_id and role_id != "":
        role_id_obj = ObjectId(role_id)
        target_users = [user for user in target_users if role_id_obj in user.roles]

    # Дополнительная фильтрация по сервису
    service_name = filter_params.get("service_name")
    if service_name and service_name != "":
        target_users = [
            user
            for user in target_users
            if user.services
            and any(isinstance(service, dict) and service.get("name") == service_name for service in user.services)
        ]

    # Исключаем пользователя-донора из списка целевых пользователей
    target_users = [user for user in target_users if user.login != donor_login]

    # Обновляем роли для каждого целевого пользователя
    updated_count = 0
    for user in target_users:
        user.roles = donor_user.roles
        await engine.save(user)
        updated_count += 1

    return {"status": "success", "updated_count": updated_count}
