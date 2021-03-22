import inspect
import os
from typing import List, Type

from fastapi import APIRouter, HTTPException, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from odmantic import ObjectId
from odmantic import Model
from pydantic.fields import ModelField
from pydantic.main import BaseModel

from core.srv.config import ROOT_DIR

from ..auth.models import Permission, Role, User, UserInLogin
from ..srv.db.mongodb import engine
from ..srv.security.security import get_password_hash, verify_password
from ..srv.security.token import create_access_token

# TODO: Сделать общую функцию для моделей
dir = os.path.join(str(ROOT_DIR), 'core', 'admin', 'templates')
templates = Jinja2Templates(directory=dir)
router = APIRouter()


async def get_item_from_id(request, model):
    item_id = request.path_params['obj_id']
    if item_id == 'new':
        item_id = '000000000000000000000000'

    item = await engine.find_one(model, model.id == ObjectId(item_id))
    return item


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
    return templates.TemplateResponse('login.html', context={'error': error, 'request': request})


@router.get('/users')
async def users_get(request: Request):
    users = await engine.find(User)
    roles = await engine.find(Role)
    return templates.TemplateResponse("users.html", {"request": request,
                                                     "users": users,
                                                     'roles': roles
                                                     })


# TODO: Сделать редирект нормально и отображение уже выбранных пермишенов
@router.get('/users/{login}')
async def user_get(request: Request, login: str):
    item = await engine.find_one(User, User.login == login)
    roles = await engine.find(Role)
    return templates.TemplateResponse("user.html", {"request": request,
                                                                            "data": item,
                                                                            'roles': roles
                                                                            })


@router.post('/users/{login}')
async def user_post(request: Request, login: str):
    user = await engine.find_one(User, User.login == login)
    form = await request.form()

    if user is None:
        if login == 'new':
            user = User(login=form._dict['login'])
        else:
            raise HTTPException(404, detail='user not found')

    try:
        roles_list = []
        for i in form._list[2:]:
            role = await engine.find_one(Role, Role.id == ObjectId(i[1]))
            roles_list.append(role.id)
        # item.login = form._dict['login']
        user.roles = roles_list

        if form._dict['password'] is not None:
            user.hashed_password = get_password_hash(form._dict['password'])

        await engine.save(user)

        return RedirectResponse('/admin/users', status_code=303)
    except Exception as e:
        print("Failed to add data.")
        print(e)


@router.get('/user-delete/{obj_id}')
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
                                                     "items": items,
                                                     'permissions': permissions})


# TODO: Сделать отображение уже выбранных пермишенов
@router.get('/roles/{obj_id}')
async def role_get(request: Request):
    print('ggggggggggggggggggggggggggggggggggggggggggggggggggg', )
    item = await get_item_from_id(request, Role)
    print('ggggggggggggggggggggggggggggggggggggggggggggggggggg', item)
    if not item is None and item.disabled is None:
        item.disabled = False

    permissions = await engine.find(Permission)
    return templates.TemplateResponse("role.html", {"request": request,
                                                           "data": item,
                                                           'permissions': permissions
                                                           })


@router.post('/roles/{obj_id}')
async def role_post(request: Request):
    item = await get_item_from_id(request, Role)

    if item is None:
        if request.path_params['obj_id'] == 'new':
            item = Role(name='', access=[], disabled=False)
        else:
            raise HTTPException(404, detail='role not found')

    try:
        form = await request.form()
        perms_list = []
        form_list = form._list[1:]
        for i in form_list:
            if i[0] == 'permissions[]':
                perms = await engine.find_one(Permission, Permission.id == ObjectId(i[1]))
                perms_list.append(perms.id)

        form_dict = form._dict
        item.name = form_dict['name']
        item.access = perms_list

        if form_dict.__contains__('disabled'):
            item.disabled = form_dict['disabled']

        await engine.save(item)

        return RedirectResponse('/admin/roles', status_code=303)
    except Exception as e:
        print("Failed to add data.")
        print(e)


@router.get('/role-delete/{obj_id}')
async def role_delete(request: Request):
    try:
        item = await get_item_from_id(request, Role)

        # item = await engine.find_one(Role, Role.id == ObjectId(request.path_params['obj_id']))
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
        print("Failed delete")
        print(e)
    return RedirectResponse("/admin/roles")


@router.get('/permissions')
async def permissions_get(request: Request):
    items = await engine.find(Permission)
    return templates.TemplateResponse("permissions.html", {"request": request, "items": items})


@router.get('/permissions/{obj_id}')
async def permission_get(request: Request):
    # permission_id = request.path_params['obj_id']
    # if permission_id == 'new':
    #     permission_id = '000000000000000000000000'
    #
    # item = await engine.find_one(Permission, Permission.id == ObjectId(permission_id))

    item = await get_item_from_id(request, Permission)
    return templates.TemplateResponse("permission.html", {"request": request, "data": item})


@router.post('/permissions/{obj_id}')
async def permissions_post(request: Request):
    # item_id = request.path_params['obj_id']
    # if item_id == 'new':
    #     item_id = '000000000000000000000000'
    #
    # item = await engine.find_one(Permission, Permission.id == ObjectId(item_id))
    # if item is None:
    #     if item_id == '000000000000000000000000':
    #         item = Permission(endpoint='', method='')
    #     else:
    #         raise HTTPException(404, detail='permission not found')

    item = await get_item_from_id(request, Permission)

    print('eeeeeeeeeeeeeeeeeeeeeeeee', request.path_params)
    if item is None:
        if request.path_params['obj_id'] == 'new':
            item = Permission(endpoint='', method='')
        else:
            raise HTTPException(404, detail='permission not found')
    print('jjjjjjjjjjjjjjjj', item)
    if request.method == 'POST':
        try:
            form = await request.form()
            print('oooooooooooooooooooooooooo', form._dict)

            item.endpoint = form._dict['endpoint']
            item.method = form._dict['method'].upper()

            await engine.save(item)

            return RedirectResponse('/admin/permissions', status_code=303)
        except Exception as e:
            print("Failed to add data.")
            print(e)


@router.get('/permission-delete/{obj_id}')
async def permissions_delete(request: Request):
    try:
        item = await engine.find_one(Permission, Permission.id == ObjectId(request.path_params['obj_id']))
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
        print("Failed delete")
        print(e)
    return RedirectResponse("/admin/permissions")
