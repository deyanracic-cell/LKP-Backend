import re

from dependency_injector.wiring import inject, Provide
from email_validator import EmailNotValidError, validate_email
from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from odmantic import ObjectId
from core.api.apps.auth.models import Permission, Role, User, Service
from core.base.schemas.responses import SuccessResponseData
from core.models import get_item_from_id
from core.srv.config import TEMPLATES_DIR, PREFIX_ADMIN
from core.srv.db.mongodb import engine
from core.srv.func.func import to_object_id, get_user_from_login
from core.srv.security.security import get_password_hash
from core.srv.func.func import get_item_user
from core.api.apps.user_managers.user_services_managers import UserServiceRoleDBManger
from core.srv.services.users.containers import UsersAppContainer
from core.srv.services.users.services.user import UserService

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get('/users')
async def users_get(request: Request):
    users = await engine.find(User, limit=100)
    roles = await engine.find(Role)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("users.html", {"request": request,
                                                     "users": users,
                                                     'roles': roles,
                                                     'user_auth': user_auth})


@router.post('/users_search')
async def users_list(request: Request):
    """
    Список пользователей
    """
    form = await request.form()
    login = form.get('login')
    card = form.get('card')
    name = form.get('name')
    email = form.get('email')
    phone = form.get('phone')

    params = {}

    if card and card != '':
        params["card"] = card
    if name and name != '':
        params["name"] = {"$regex": re.escape(name), "$options": "i"}
    if email and email != '':
        params["email"] = {"$regex": re.escape(email), "$options": "i"}
    if phone and phone != '':
        params["phone"] = phone
    if login and login != '':
        params["_id"] = {"$regex": re.escape(login),
                         "$options": "i"}  # находит все, включающие логин, без учета регистра

    data = await engine.find(User, params, limit=100)

    return {'data': data}


async def roles_with_selected(selected_roles):
    roles = []
    _roles = await engine.find(Role)
    for role in _roles:
        selected = False
        for selected_role in selected_roles:
            if selected_role == role.id:
                selected = True
                break
        roles.append({'id': role.id, 'name': role.name, 'selected': selected})

    return roles


async def permissions_with_selected(selected_permissions):
    permissions = []

    _permissions = await engine.find(Permission)
    for permission in _permissions:
        selected = False
        for selected_permission in selected_permissions:
            if selected_permission == permission.id:
                selected = True
                break
        permissions.append({'id': permission.id,
                            'method': permission.method,
                            'endpoint': permission.endpoint,
                            'selected': selected})

    return permissions


@router.get('/users/{login}')
@inject
async def user_get(request: Request, login: str,
                   user_service: UserService = Depends(
                       Provide[UsersAppContainer.user_service])
                   ):
    user = await user_service.get_user_by_id(login)
    roles = await roles_with_selected(user.roles if user else [])
    user_auth = await get_item_user(request)

    return templates.TemplateResponse("user.html", {"request": request,
                                                    "data": user,
                                                    'roles': roles,
                                                    'login_old': login,
                                                    'user_auth': user_auth})


@router.post('/users/{login}')
async def user_post(request: Request, login: str):
    form = await request.form()
    if login == 'new':
        new_login = form.get('login')
        old_user = await get_user_from_login(new_login)
        if old_user:
            raise HTTPException(400, detail=f'User {new_login} exist')
        user = User(login=new_login.lower())
    else:
        user = await get_user_from_login(login)
    if user is None:
        raise HTTPException(400, detail=f'User not found')

    try:
        user.name = form.get('name')
        user.email = form.get('email')
        user.phone = form.get('phone')
        user.UUID = form.get('UUID')
        user.not_use_phone = form.get('not_use_phone')

        roles_list = []
        form_roles = form.getlist('roles[]')
        for i in form_roles:
            obj_id = to_object_id(i)
            if obj_id:
                role = await engine.find_one(Role, Role.id == obj_id)
                roles_list.append(role.id)
        user.roles = roles_list

        psw = form.get('password')
        if psw is not None and psw != '':
            user.hashed_password = get_password_hash(psw)

        if user.email:
            try:
                validate_email(user.email, check_deliverability=False)
            except EmailNotValidError as e:
                raise HTTPException(400, detail=f'Invalid email: {e}')

        await engine.save(user)

        return {'resultCode': 0, 'messages': [], 'data': []}
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to add data: {e}')


@router.get('/user-delete/{elm_id}')
async def user_delete(request: Request, elm_id: str):
    try:
        user = await engine.find_one(User, User.login == elm_id)
        if user is None:
            raise HTTPException(400, detail='User not found')
        await engine.delete(user)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to user delete: {e}')

    return RedirectResponse(f'{PREFIX_ADMIN}/users')


@router.get('/roles')
async def roles_get(request: Request):
    items = await engine.find(Role)
    permissions = await engine.find(Permission)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("roles.html", {"request": request,
                                                     "items": items,
                                                     'permissions': permissions,
                                                     'user_auth': user_auth})


@router.get('/role_list')
async def roles_list():
    """
    Список ролей
    """
    roles = await engine.find(Role)
    return roles


# TODO: Сделать отображение уже выбранных пермишенов
@router.get('/roles/{id}')
async def role_get(request: Request, id):
    item = await get_item_from_id(request, Role)
    if not item is None and item.disabled is None:
        item.disabled = False

    permissions = await permissions_with_selected(item.access if item else [])
    user_auth = await get_item_user(request)

    return templates.TemplateResponse("role.html", {"request": request,
                                                    "data": item,
                                                    "role_old": id,
                                                    'permissions': permissions,
                                                    'user_auth': user_auth})


@router.post('/roles/{id}')
async def role_post(request: Request, id):
    item = await get_item_from_id(request, Role)
    form = await request.form()

    if item is None:
        if id == 'new':
            item = Role(name=form.get('name'), access=[], disabled=False)
        else:
            raise HTTPException(400, detail=f'Role not found')
    try:
        perms_list = []
        form_perms = form.getlist('permissions[]')
        for i in form_perms:
            perms = await engine.find_one(Permission, Permission.id == ObjectId(i))
            perms_list.append(perms.id)

        if len(perms_list) == 0:
            raise HTTPException(400, detail=f'Permissions not changed')

        item.name = form.get('name')
        item.access = perms_list
        item.disabled = form.get('disabled')

        await engine.save(item)
        return {'resultCode': 0, 'messages': [], 'data': []}
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to add data: {e}')


@router.get('/role-delete/{id}')
async def role_delete(request: Request):
    try:
        item = await get_item_from_id(request, Role)

        if item is None:
            raise HTTPException(400, detail='Role not found')

        await engine.delete(item)
        # Дальше костыль для обновления юзеров, у которых была эта роль
        users = await engine.find(User)
        for user in users:
            for role in user.roles:
                if role == item.id:
                    index = user.roles.index(role)
                    user.roles.pop(index)
                    await engine.save(user)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to add data: {e}')

    return RedirectResponse(f'{PREFIX_ADMIN}/roles')


@router.get('/permissions')
async def permissions_get(request: Request):
    items = await engine.find(Permission, sort=Permission.endpoint)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("permissions.html", {'request': request,
                                                           'items': items,
                                                           'user_auth': user_auth})


@router.get('/permissions/{id}')
async def permission_get(request: Request):
    item = await get_item_from_id(request, Permission)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("permission.html", {'request': request,
                                                          'data': item,
                                                          'user_auth': user_auth})


@router.post('/permissions/{id}')
async def permissions_post(request: Request):
    item = await get_item_from_id(request, Permission)

    if item is None:
        if request.path_params['id'] == 'new':
            item = Permission(endpoint='', method='')
        else:
            raise HTTPException(400, detail='Permission not found')

    if request.method == 'POST':
        try:
            form = await request.form()
            form_fields = form._dict
            item.endpoint = form_fields['endpoint']
            item.method = form_fields['method'].upper()

            await engine.save(item)

            return RedirectResponse(f'{PREFIX_ADMIN}/permissions', status_code=303)
        except HTTPException as e:
            raise HTTPException(400, detail=e.detail)
        except Exception as e:
            raise HTTPException(400, detail=f'Failed to add data: {e}')


@router.get('/permission-delete/{id}')
async def permissions_delete(request: Request):
    try:
        item = await engine.find_one(Permission, Permission.id == ObjectId(request.path_params['id']))
        if item is None:
            raise HTTPException(400, detail='Permission not found')

        await engine.delete(item)
        roles = await engine.find(Role)
        for role in roles:
            for permis in role.access:
                if permis == item.id:
                    index = role.access.index(permis)
                    role.access.pop(index)
                    await engine.save(role)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to permission delete: {e}')

    return RedirectResponse(f'{PREFIX_ADMIN}/permissions')


@router.get('/services')
async def services_get(request: Request):
    services = await engine.find(Service)
    roles = await engine.find(Role)
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("services.html", {'request': request,
                                                        'services': services,
                                                        'roles': roles,
                                                        'user_auth': user_auth})


@router.get('/services/{service_name}')
async def service_get(request: Request, service_name):
    service = await engine.find_one(Service, Service.name == service_name)

    selected_roles = await roles_with_selected(service.roles if service else [])
    user_auth = await get_item_user(request)
    return templates.TemplateResponse("service.html", {'request': request,
                                                       'roles': selected_roles,
                                                       'service': service,
                                                       'service_name': service_name,
                                                       'user_auth': user_auth})


@router.post('/services/{service_name}')
async def services_post(request: Request, service_name):
    try:
        form = await request.form()
        service = await engine.find_one(Service, Service.name == service_name)

        if service is None:
            if service_name == 'new':
                service = Service(name=form.get('name').strip())
            else:
                raise HTTPException(400, detail=f'service not found')

        role_list = list(map(ObjectId, form.getlist('roles[]')))
        user_service_role_db_manger = UserServiceRoleDBManger(new_roles=role_list, service=service)
        await user_service_role_db_manger.change_user_roles_by_service_v1()

        if not role_list:
            raise HTTPException(400, detail=f'Roles not changed')
        service.roles = role_list
        service.title = form.get('title').strip()
        service.description = form.get('description').strip()
        service.code = form.get('code').strip()
        service.partner_view = form.get('partner_view')
        await engine.save(service)

        return SuccessResponseData()
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to add data: {e}')


@router.get('/services/delete/{service_name}')
async def delete_service(request: Request, service_name):
    try:
        service = await engine.find_one(Service, Service.name == service_name)
        user_service_role_db_manger = UserServiceRoleDBManger(new_roles=[], service=service)
        await user_service_role_db_manger.change_user_roles_by_service_v1()
        await user_service_role_db_manger.delete_services_of_user()


        if service is None:
            raise HTTPException(400, detail='Service not found')

        await engine.delete(service)
    except HTTPException as e:
        raise HTTPException(400, detail=e.detail)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to add data: {e}')
    return RedirectResponse(f'{PREFIX_ADMIN}/services')
