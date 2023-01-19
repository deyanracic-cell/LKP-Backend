from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from core.containers import containers
from core.srv.config import TEMPLATES_DIR, PREFIX_ADMIN, FAILED_LOGINS_EXPIRES_IN
from core.srv.db.mongodb import engine
from core.srv.func.func import get_item_user, get_user_from_login
from core.srv.services.security.containers import SecurityAppContainer
from core.srv.services.security.exceptions.login import SecurityExceedingLimitLoginException
from core.srv.services.security.services.user_security import UserSecurityService

templates = Jinja2Templates(directory=TEMPLATES_DIR)
router = APIRouter()


@router.get('/')
async def start_get(request: Request):
    token = request.cookies.get('token')
    userlogin = request.cookies.get('userlogin')
    if token is None or userlogin is None:
        return RedirectResponse(f'{PREFIX_ADMIN}/login', status_code=303)

    user_auth = await get_user_from_login(userlogin)
    return templates.TemplateResponse("start.html",
                                      {"request": request, "user_auth": user_auth, "userlogin": userlogin})


@router.route("/login", methods=['GET', 'POST'])
@inject
async def login(request: Request,
                user_security_service: UserSecurityService = Depends(
                    Provide[SecurityAppContainer.user_security_service])
                ):
    form = await request.form()
    error = None
    if request.method == 'POST':
        login = form.__getitem__('username')
        user = await get_user_from_login(login)
        try:
            if user is None or not await containers['security'].login_service().verify_password(
                    request.client.host,
                    login,
                    form.__getitem__(
                        'password'),
                    user.hashed_password):
                error = 'Invalid login or password!'
            else:
                token_data = user_security_service.create_token_data_by_user(user=user)

                # user.access_token = token_data.access_token
                # user.refresh_token = token_data.refresh_token
                # await engine.save(user)
                response = RedirectResponse(f'{PREFIX_ADMIN}', status_code=303)
                response.set_cookie(key="token", value=token_data.access_token)
                response.set_cookie(key="refresh", value=token_data.refresh_token)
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

    # if user_auth:
        # user_auth.access_token = None
        # user_auth.refresh_token = None
        # await engine.save(user_auth)

    response.delete_cookie(key="token")
    response.delete_cookie(key="refresh")
    response.delete_cookie(key="userlogin")

    return response

