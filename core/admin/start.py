import os

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from core.srv.config import ROOT_DIR
from core.auth.models import User
from core.srv.db.mongodb import engine
from core.srv.security.security import get_password_hash, verify_password
from core.srv.security.token import create_access_token, create_refresh_token

from core.srv.func.func import get_item_user


# TODO: Сделать общую функцию для моделей
dir = os.path.join(str(ROOT_DIR), 'static', 'admin', 'templates')
# dir = os.path.join(str(ROOT_DIR), 'core', 'admin', 'static', 'templates')
templates = Jinja2Templates(directory=dir)
router = APIRouter()


@router.get('/')
async def start_get(request: Request):
    token = request.cookies.get('token')
    userlogin = request.cookies.get('userlogin')
    if token is None or userlogin is None:
        return RedirectResponse("/admin/login", status_code=303)

    user_auth = await engine.find_one(User, User.login == userlogin)
    return templates.TemplateResponse("start.html",
                                      {"request": request, "user_auth": user_auth, "userlogin": userlogin})


@router.route("/login", methods=['GET', 'POST'])
async def login(request: Request):
    form = await request.form()
    error = None
    if request.method == 'POST':
        user = await engine.find_one(User, User.login == form._dict['username'])
        if user is None:
            error = 'Неверный логин!'
        elif not verify_password(form._dict['password'], user.hashed_password):
            error = 'Неверный пароль!'
        else:
            user.access_token = create_access_token(data={"username": user.login})
            user.refresh_token = create_refresh_token(data={"username": user.login})
            await engine.save(user)
            response = RedirectResponse("/admin", status_code=303)
            response.set_cookie(key="token", value=user.access_token)
            response.set_cookie(key="refresh", value=user.refresh_token)
            response.set_cookie(key="userlogin", value=user.login)
            return response
    return templates.TemplateResponse('login.html', context={'error': error,
                                                             'request': request,
                                                             'user_name': 'Admin'})


@router.get("/exit")
async def logout(request: Request):
    user_auth = await get_item_user(request)
    response = RedirectResponse("/admin/login", status_code=303)

    if user_auth:
        user_auth.access_token = None
        user_auth.refresh_token = None
        await engine.save(user_auth)

    response.delete_cookie(key="token")
    response.delete_cookie(key="refresh")
    response.delete_cookie(key="userlogin")

    return response
