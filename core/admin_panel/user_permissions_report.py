from fastapi import APIRouter, Request, Query
from fastapi.templating import Jinja2Templates
from odmantic import ObjectId
from typing import Optional, List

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
    service_name: Optional[str] = None
):
    """
    Отчет по правам пользователей в разрезе ролей/сервисов
    """
    users = await engine.find(User)
    permissions = await engine.find(Permission)
    roles = await engine.find(Role)
    services = await engine.find(Service)
    user_auth = await get_item_user(request)
    
    # Фильтрация пользователей по роли, если указан role_id
    filtered_users = users
    if role_id:
        role_id_obj = ObjectId(role_id)
        filtered_users = [user for user in users if role_id_obj in user.roles]
    
    # Фильтрация пользователей по сервису, если указан service_name
    if service_name:
        filtered_users = [user for user in filtered_users if user.services and any(
            isinstance(service, dict) and service.get('name') == service_name 
            for service in user.services
        )]
    
    # Подготовка данных для отчета
    user_permissions_data = []
    
    for user in filtered_users:
        user_data = {
            "user": user,
            "permissions": {}
        }
        
        # Получаем все права пользователя через его роли
        all_roles = await engine.find(Role)
        role_map = {str(role.id): role for role in all_roles}
        
        # Получаем все права пользователя через его роли
        user_permission_ids = set()
        for role_id in user.roles:
            role = role_map.get(str(role_id))
            if role:
                user_permission_ids.update(role.access)
        
        # Заполняем данные о правах
        for permission in permissions:
            user_data["permissions"][str(permission.id)] = str(permission.id) in [str(p_id) for p_id in user_permission_ids]
        
        user_permissions_data.append(user_data)
    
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
            "selected_service_name": service_name
        }
    ) 