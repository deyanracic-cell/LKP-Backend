from fastapi import Request
from fastapi.responses import RedirectResponse
from starlette.exceptions import HTTPException

from core.auth.models import Permission, Role, User
from core.srv.config import API_VERSION
from core.srv.db.mongodb import engine
from core.srv.security.token import ExpiredSignatureError, decode_token


def endpoint(request: Request) -> str:
    parts_path = request.url.path.split('/')
    exclusion = [API_VERSION[1:]]
    path_index = 1
    path_len = len(parts_path)
    if path_len > 1 and parts_path[1] in exclusion and exclusion != ['']:
        path_index += 1
        if path_len > 2 and parts_path[2] in exclusion:
            path_index += 1
    return parts_path[path_index]


async def user_has_access(request: Request, user: User) -> bool:
    endpnt = endpoint(request)
    data = await has_access(user, endpnt, request.method)
    return data


async def has_access(user: User, endpnt: str, method: str) -> bool:
    if user.roles is None:
        return False
    for role_id in user.roles:
        role = await engine.find_one(Role, Role.id == role_id)
        for access_id in role.access:
            permis = await engine.find_one(Permission, Permission.id == access_id)
            if endpnt == permis.endpoint and method == permis.method:
                return True
    return False


async def user_authorized(token):
    return await engine.find_one(User, User.access_token == token)


async def user_authorized_refresh(refresh_token):
    return await engine.find_one(User, User.refresh_token == refresh_token)


async def verify_token_cookie(request: Request):
    token = request.cookies.get('token')
    user = await user_authorized(token) if token else None
    if not token or not await user_authorized(token):
        raise HTTPException(status_code=401, detail="Неавторизованный пользователь")

    if not await user_has_access(request, user):
        raise HTTPException(status_code=403, detail="Нет прав на операцию")


async def verify_token_header(request: Request):
    raw_token = request.headers.get('Authorization')
    if raw_token is None or raw_token.split(' ')[0] != 'JWT' or len(raw_token) < 2:
        raise HTTPException(status_code=401, detail="Неверный формат токена")

    token = raw_token.split(' ')[1]
    user = await user_authorized(token)
    if not token or not user:
        raise HTTPException(status_code=401, detail="Неавторизованный пользователь")

    is_secure = await user_has_access(request, user)

    if not is_secure:
        raise HTTPException(status_code=403, detail="Нет прав на операцию")

    try:
        decode_token(token)
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Истек срок действия токена")