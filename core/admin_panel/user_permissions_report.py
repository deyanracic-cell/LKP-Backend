import re
from typing import Any, Dict, Optional

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from odmantic import ObjectId, query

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
    sort_column: Optional[str] = None,
    sort_direction: Optional[str] = "asc",
):
    """
    Отчет по пользователям в разрезе прав/ролей/сервисов
    """
    # Валидация page_size
    allowed_page_sizes = [10, 25, 50, 75, 100]
    if page_size not in allowed_page_sizes:
        page_size = 50
    
    # Получаем разрешения с правильной сортировкой по методу и endpoint
    permission_collection = engine.get_collection(Permission)
    permission_docs = await permission_collection.find().sort([("method", 1), ("endpoint", 1)]).to_list(length=None)
    permissions = [Permission.model_validate_doc(doc) for doc in permission_docs]
    roles = await engine.find(Role)
    services = await engine.find(Service)
    user_auth = await get_item_user(request)

    params = {}

    if login:
        logins = [login_item.strip() for login_item in login.split(",") if login_item.strip()]
        if len(logins) == 1:
            params["_id"] = {"$regex": re.escape(login), "$options": "i"}
        else:
            params["_id"] = {"$in": logins}

    if name:
        params["name"] = {"$regex": re.escape(name), "$options": "i"}
    if role_id:
        role_id_obj = ObjectId(role_id)
        params["roles"] = role_id_obj

    # Базовый подсчет пользователей для пагинации с учетом фильтров
    base_users_count = await engine.count(User, params)

    need_service_filtering = False
    users_with_service = None

    # Если указан фильтр по сервису, получаем всех пользователей с этим сервисом
    if service_name:
        need_service_filtering = True
        all_matching_users = await engine.find(User, params)
        users_with_service = [
            user
            for user in all_matching_users
            if user.services and any(isinstance(service, str) and service == service_name for service in user.services)
        ]
        total_users = len(users_with_service)
    else:
        total_users = base_users_count

    sort_expr = None
    if sort_column:
        if sort_direction == "asc":
            if sort_column == "name":
                sort_expr = query.asc(User.name)
            elif sort_column == "login":
                sort_expr = query.asc(User.login)
        else:
            if sort_column == "name":
                sort_expr = query.desc(User.name)
            elif sort_column == "login":
                sort_expr = query.desc(User.login)

    # Для сортировки при фильтрации по сервису требуется особая обработка
    if need_service_filtering and sort_expr and users_with_service:
        if sort_column == "name":
            users_with_service.sort(key=lambda x: x.name or "", reverse=(sort_direction == "desc"))
        elif sort_column == "login":
            users_with_service.sort(key=lambda x: x.login or "", reverse=(sort_direction == "desc"))

    total_pages = (total_users + page_size - 1) // page_size if total_users > 0 else 1

    if page > total_pages:
        page = 1

    skip = (page - 1) * page_size if page > 0 else 0
    limit = page_size

    if need_service_filtering:
        start_idx = skip
        end_idx = start_idx + limit
        filtered_users = users_with_service[start_idx:end_idx] if start_idx < len(users_with_service) else []
    else:
        users = await engine.find(User, params, skip=skip, limit=limit, sort=sort_expr)
        filtered_users = users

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

        # Обработка сервисов пользователя
        if user.services and isinstance(user.services, list):
            for service in user.services:
                if service:
                    user_data["services"].append(service)

        # Обработка разрешений пользователя, если выбран тип отображения "permissions"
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

    return templates.TemplateResponse(
        "permissions_report.html",
        {
            "request": request,
            "users": filtered_users,
            "permissions": permissions,
            "roles": roles,
            "services": services,
            "user_permissions_data": user_permissions_data,
            "user_auth": user_auth,
            "active_nav": "permissions_report",
            "selected_role_id": role_id,
            "selected_service_name": service_name,
            "selected_display_type": display_type,
            "total_users": total_users,
            "current_page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "filters": {
                "login": login or "",
                "name": name or "",
            },
            "sort": {"column": sort_column, "direction": sort_direction},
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
            if user.services and any(isinstance(service, str) and service == service_name for service in user.services)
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
            if user.services and any(isinstance(service, str) and service == service_name for service in user.services)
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
