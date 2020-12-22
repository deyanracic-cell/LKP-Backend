from fastapi import Request, HTTPException, Form, Depends, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi import APIRouter
from ..auth.models import User, UserInLogin, Role, Permission
from ..srv.db.mongodb import engine
from odmantic import ObjectId
from ..srv.security.security import get_password_hash, verify_password
from ..srv.security.token import create_access_token
from core.srv.config import ROOT_DIR
import os


#TODO: Сделать общую функцию для моделей
dir = os.path.join(str(ROOT_DIR), 'core', 'admin', 'templates')
templates = Jinja2Templates(directory=dir)
router = APIRouter()


#TODO: Сделать через сессии.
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
            response.set_cookie("Se")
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
    
    
@router.post('/users')
async def users_post(request: Request):
    form = await request.form()
    try:
        roles_list = []
        for i in form._list[2:]:
            role = await engine.find_one(Role, Role.id == ObjectId(i[1]))
            roles_list.append(role.id)
        user = User(login=form._dict['login'],
                    hashed_password=get_password_hash(form._dict['password']),
                    roles=roles_list)
        await engine.save(user)
        return RedirectResponse(request.url.path, status_code=303)
    except Exception as e:
        print("Failed to add data.")
        print(e)


#TODO: Сделать редирект нормально и отображение уже выбранных пермишенов
@router.get('/user-update/{obj_id}')
async def user_update_get(request: Request):
    item = await engine.find_one(User, User.id == ObjectId(request.path_params['obj_id']))
    roles = await engine.find(Role)
    return templates.TemplateResponse("user-update.html", {"request": request,
                                                           "data": item,
                                                           'roles': roles
                                                           })


@router.post('/user-update/{obj_id}')
async def user_update_post(request: Request):
    item = await engine.find_one(User, User.id == ObjectId(request.path_params['obj_id']))
    form = await request.form()
    try:
        roles_list = []
        for i in form._list[2:]:
            role = await engine.find_one(Role, Role.id == ObjectId(i[1]))
            roles_list.append(role.id)
        item.login = form._dict['login']
        item.roles = roles_list
        if form._dict['password'] is not None:
            item.hashed_password = get_password_hash(form._dict['password'])
        await engine.save(item)
        return RedirectResponse('/admin/users', status_code=303)
    except Exception as e:
        print("Failed to add data.")
        print(e)


@router.get('/user-delete/{obj_id}')
async def user_delete(request: Request):
    try:
        item = await engine.find_one(User, User.id == ObjectId(request.path_params['obj_id']))
        if item is None:
            raise HTTPException(404)
        await engine.delete(item)
    except Exception as e:
        print("Failed delete")
        print(e)
    return RedirectResponse("/admin/users")


@router.get('/roles')
async def roles_get(request: Request):
    items = await engine.find(Role)
    permissions = await engine.find(Permission)
    return templates.TemplateResponse("roles.html", {"request": request,
                                                     "items": items,
                                                     'permissions': permissions})


@router.post('/roles')
async def roles_post(request: Request):
    if request.method == 'POST':
        form = await request.form()
        try:
            perms_list = []
            for i in form._list[1:]:
                perms = await engine.find_one(Permission, Permission.id == ObjectId(i[1]))
                perms_list.append(perms.id)
            role = Role(name=form._dict['name'],
                        access=perms_list)
            await engine.save(role)
            return RedirectResponse(request.url.path, status_code=303)
        except Exception as e:
            print("Failed to add data.")
            print(e)


#TODO: Сделать отображение уже выбранных пермишенов
@router.get('/role-update/{obj_id}')
async def role_update_get(request: Request):
    item = await engine.find_one(Role, Role.id == ObjectId(request.path_params['obj_id']))
    permissions = await engine.find(Permission)
    return templates.TemplateResponse("role-update.html", {"request": request,
                                                           "data": item,
                                                           'permissions': permissions
                                                           })


@router.post('/role-update/{obj_id}')
async def role_update_post(request: Request):
    item = await engine.find_one(Role, Role.id == ObjectId(request.path_params['obj_id']))
    if request.method == 'POST':
        form = await request.form()
        try:
            perms_list = []
            for i in form._list[1:]:
                perms = await engine.find_one(Permission, Permission.id == ObjectId(i[1]))
                perms_list.append(perms.id)
            item.name = form._dict['name']
            item.access = perms_list
            await engine.save(item)
            return RedirectResponse('/admin/roles', status_code=303)
        except Exception as e:
            print("Failed to add data.")
            print(e)


@router.get('/role-delete/{obj_id}')
async def role_delete(request: Request):
    try:
        item = await engine.find_one(Role, Role.id == ObjectId(request.path_params['obj_id']))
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


@router.post('/permissions')
async def permissions_post(request: Request):
    if request.method == 'POST':
        form = await request.form()
        try:
            permission = Permission(endpoint=form._dict['endpoint'],
                                    method=form._dict['method'].upper())
            await engine.save(permission)
            return RedirectResponse(request.url.path, status_code=303)
        except Exception as e:
            print("Failed to add data.")
            print(e)


@router.get('/permission-update/{obj_id}')
async def permissions_update_get(request: Request):
    item = await engine.find_one(Permission, Permission.id == ObjectId(request.path_params['obj_id']))
    return templates.TemplateResponse("permission-update.html", {"request": request, "data": item})


@router.post('/permission-update/{obj_id}')
async def permissions_update_post(request: Request):
    item = await engine.find_one(Permission, Permission.id == ObjectId(request.path_params['obj_id']))
    if request.method == 'POST':
        form = await request.form()
        try:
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
        #Ниже полный ахтунг
        roles = await engine.find(Role)
        for role in roles:
            for permis in role.access:
                if permis == item.id:
                    index = role.access.index(permis)
                    role.access.pop(index)
                    await engine.save(role)
        # # Дальше костыль для обновления юзеров, у которых была эта роль
        # roles = await engine.find(Role)
        # users = await engine.find(User)
        # for user in users:
        #     for role in user.roles:
        #         for new_role in roles:
        #             if role.id == new_role.id:
        #                 index = user.roles.index(role)
        #                 user.roles.pop(index)
        #                 user.roles.append(new_role)
        #                 await engine.save(user)
    except Exception as e:
        print("Failed delete")
        print(e)
    return RedirectResponse("/admin/permissions")

