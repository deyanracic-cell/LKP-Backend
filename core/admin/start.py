from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from core.srv.config import TEMPLATES_DIR, PREFIX_ADMIN, FAILED_LOGINS_EXPIRES_IN
from core.auth.models import User
from core.srv.db.mongodb import engine
from core.srv.security.container.security import SecurityContainer
from core.srv.security.exceptions import SecurityExceedingLimitLoginException
from core.srv.security.token import create_access_token, create_refresh_token
from core.srv.func.func import get_item_user

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()
security_container = SecurityContainer()


@router.get('/')
async def start_get(request: Request):
    token = request.cookies.get('token')
    userlogin = request.cookies.get('userlogin')
    if token is None or userlogin is None:
        return RedirectResponse(f'{PREFIX_ADMIN}/login', status_code=303)

    user_auth = await engine.find_one(User, User.login == userlogin)
    return templates.TemplateResponse("start.html",
                                      {"request": request, "user_auth": user_auth, "userlogin": userlogin})


@router.route("/login", methods=['GET', 'POST'])
async def login(request: Request):
    form = await request.form()
    error = None
    if request.method == 'POST':
        login = form.__getitem__('username')
        user = await engine.find_one(User, User.login == login)
        try:
            if user is None or not await security_container.login_service().verify_password(request.client.host,
                                                                                            login,
                                                                                            form.__getitem__(
                                                                                                'password'),
                                                                                            user.hashed_password):
                error = 'Invalid login or password!'
            else:
                user.access_token = create_access_token(data={"username": user.login})
                user.refresh_token = create_refresh_token(data={"username": user.login})
                await engine.save(user)
                response = RedirectResponse(f'{PREFIX_ADMIN}', status_code=303)
                response.set_cookie(key="token", value=user.access_token)
                response.set_cookie(key="refresh", value=user.refresh_token)
                response.set_cookie(key="userlogin", value=user.login)

                return response
        except SecurityExceedingLimitLoginException:
            error = f'Failed login attempts limit exceeded. Please try again in {FAILED_LOGINS_EXPIRES_IN} minutes...'

    return templates.TemplateResponse('login.html', context={'error': error,
                                                             'request': request})


@router.get("/exit")
async def logout(request: Request):
    user_auth = await get_item_user(request)
    response = RedirectResponse(f'{PREFIX_ADMIN}/login', status_code=303)

    if user_auth:
        user_auth.access_token = None
        user_auth.refresh_token = None
        await engine.save(user_auth)

    response.delete_cookie(key="token")
    response.delete_cookie(key="refresh")
    response.delete_cookie(key="userlogin")

    return response
