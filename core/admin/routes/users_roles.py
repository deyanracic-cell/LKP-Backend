import os
from typing import Union

from fastapi import APIRouter, HTTPException, Request, Body
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from odmantic import ObjectId
from core.models import get_item_from_id
from core.srv.config import ROOT_DIR
from core.auth.models import Permission, Role, User
from core.srv.db.mongodb import engine
from core.srv.func.func import to_object_id
from core.srv.security.security import get_password_hash, verify_password
from core.srv.security.token import create_access_token
from email_validator import validate_email, EmailNotValidError

# TODO: Сделать общую функцию для моделей
dir = os.path.join(str(ROOT_DIR), 'core', 'admin', 'static', 'templates')
templates = Jinja2Templates(directory=dir)
router = APIRouter()


@router.route("/", methods=['GET', 'POST'])
async def login(request: Request):

    form = await request.form()
    error = None
    if request.method == 'POST':
        user = await engine.find_one(User, User.login == form._dict['username'])
        if user is None:
            error = 'Invalid Credentials. Please try again.'
        elif not verify_password(form._dict['password'], user.hashed_password):
            error = 'Invalid Credentials. Please try again.'
        else:
            token = create_access_token(
                data={"username": user.login})
            user.access_token = token
            await engine.save(user)
            response = RedirectResponse("/admin/users", status_code=303)
            response.set_cookie(key="token", value=user.access_token)
            return response
    return templates.TemplateResponse('login.html', context={'error': error,
                                                             'request': request,
                                                             'user_name': 'Admin'})


@router.get('/users')
async def users_get(request: Request):
    users = await engine.find(User)
    roles = await engine.find(Role)
    return templates.TemplateResponse("users.html", {"request": request,
                                                     "users": users,
                                                     'roles': roles,
                                                     'user_name': 'Admin'})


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

# TODO: Сделать редирект нормально и отображение уже выбранных пермишенов
@router.get('/users/{login}')
async def user_get(request: Request, login: str):
    item = await engine.find_one(User, User.login == login)
    roles = await roles_with_selected(item.roles if item else [])

    return templates.TemplateResponse("user.html", {"request": request,
                                                    "data": item,
                                                    'roles': roles,
                                                    'user_name': 'Admin'})


@router.post('/users/{login}')
async def user_post(request: Request, login: str):
    user = await engine.find_one(User, User.login == login)
    form = await request.form()
    form_fields = form._dict

    if user is None:
        if login == 'new':
            user = User(login=form_fields['login'])
        else:
            raise HTTPException(404, detail='user not found')

    try:
        # user.login = form._dict['login']
        user.name = form_fields['name']
        user.email = form._dict['email']
        user.UUID = form._dict['UUID']
        roles_list = []
        form_roles = form._list[4:]
        for i in form_roles:
            obj_id = to_object_id(i[1])
            if obj_id:
                role = await engine.find_one(Role, Role.id == obj_id)
                roles_list.append(role.id)
        user.roles = roles_list

        psw = form_fields['password']
        if psw is not None and psw != '':
            user.hashed_password = get_password_hash(form_fields['password'])

        if user.email:
            try:
                _email_valid = validate_email(user.email)
            except EmailNotValidError as e:
                print(str(e))
                roles = await roles_with_selected(user.roles)
                return templates.TemplateResponse('user.html', context={'error': f'invalid email:{str(e)}',
                                                                        'request': request,
                                                                        'data': user,
                                                                        'roles': roles,
                                                                        'user_name': 'Admin'})

                # return HTTPException(status_code=400, detail='invalid email')

        await engine.save(user)

        return RedirectResponse('/admin/users', status_code=303)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to add data: {str(e)}')


@router.get('/user-delete/{id}')
async def user_delete(request: Request, login: str):
    try:
        user = await engine.find_one(User, User.login == login)
        if user is None:
            raise HTTPException(404, detail='user not found')
        await engine.delete(user)
    except Exception:
        print("Failed delete")

    return RedirectResponse("/admin/users")


@router.get('/roles')
async def roles_get(request: Request):
    items = await engine.find(Role)
    permissions = await engine.find(Permission)
    return templates.TemplateResponse("roles.html", {"request": request,
                                                     "items": items.i,
                                                     'permissions': permissions,
                                                     'user_name': 'Admin'})


# TODO: Сделать отображение уже выбранных пермишенов
@router.get('/roles/{id}')
async def role_get(request: Request):
    item = await get_item_from_id(request, Role)
    if not item is None and item.disabled is None:
        item.disabled = False

    permissions = await permissions_with_selected(item.access if item else [])

    return templates.TemplateResponse("role.html", {"request": request,
                                                    "data": item,
                                                    'permissions': permissions,
                                                    'user_name': 'Admin'})


@router.post('/roles/{id}')
async def role_post(request: Request):
    item = await get_item_from_id(request, Role)

    if item is None:
        if request.path_params['id'] == 'new':
            item = Role(name='', access=[], disabled=False)
        else:
            raise HTTPException(404, detail='role not found')

    try:
        form = await request.form()
        perms_list = []
        form_perms = form._list[1:]
        for i in form_perms:
            if i[0] == 'permissions[]':
                perms = await engine.find_one(Permission, Permission.id == ObjectId(i[1]))
                perms_list.append(perms.id)

        form_fields = form._dict
        item.name = form_fields['name1']
        item.access1 = perms_list

        if form_fields.__contains__('disabled'):
            item.disabled = form_fields['disabled']

        await engine.save(item)

        return RedirectResponse('/admin/roles', status_code=303)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to add data: {str(e)}')


@router.get('/role-delete/{id}')
async def role_delete(request: Request):
    try:
        item = await get_item_from_id(request, Role)

        if item is None:
            raise HTTPException(404)
        await engine.delete(item)
        # Дальше костыль для обновления юзеров, у которых была эта роль
        users = await engine.find(User)
        for user in users:
            for role in user.roles:
                if role == item.id:
                    index = user.roles.index(role)
                    user.roles.pop(index)
                    await engine.save(user)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed to add data: {str(e)}')

    return RedirectResponse("/admin/roles")


@router.get('/permissions')
async def permissions_get(request: Request):
    items = await engine.find(Permission)
    return templates.TemplateResponse("permissions.html", {'request': request,
                                                           'items': items,
                                                           'user_name': 'Admin'})


@router.get('/permissions/{id}')
async def permission_get(request: Request):
    item = await get_item_from_id(request, Permission)
    return templates.TemplateResponse("permission.html", {'request': request,
                                                          'data': item,
                                                          'user_name': 'Admin'})


@router.post('/permissions/{id}')
async def permissions_post(request: Request):
    item = await get_item_from_id(request, Permission)

    if item is None:
        if request.path_params['id'] == 'new':
            item = Permission(endpoint='', method='')
        else:
            raise HTTPException(404, detail='permission not found')

    if request.method == 'POST':
        try:
            form = await request.form()
            form_fields = form._dict
            item.endpoint = form_fields['endpoint']
            item.method = form_fields['method'].upper()

            await engine.save(item)

            return RedirectResponse('/admin/permissions', status_code=303)
        except Exception as e:
            raise HTTPException(400, detail=f'Failed to add data: {str(e)}')


@router.get('/permission-delete/{id}')
async def permissions_delete(request: Request):
    try:
        item = await engine.find_one(Permission, Permission.id == ObjectId(request.path_params['id']))
        if item is None:
            raise HTTPException(404)

        await engine.delete(item)
        roles = await engine.find(Role)
        for role in roles:
            for permis in role.access:
                if permis == item.id:
                    index = role.access.index(permis)
                    role.access.pop(index)
                    await engine.save(role)
    except Exception as e:
        raise HTTPException(400, detail=f'Failed delete: {str(e)}')

    return RedirectResponse("/admin/permissions")
