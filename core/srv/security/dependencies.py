from fastapi import Request
from core.auth.models import User, Role, Permission
from core.srv.db.mongodb import engine
from core.srv.security.token import decode_token, ExpiredSignatureError
from starlette.exceptions import HTTPException
from core.srv.config import SRV_PREFIX, API_VERSION


def endpoint(request: Request) -> str:
    parts_path = request.url.path.split('/')
    exclusion = [SRV_PREFIX[1:], API_VERSION[1:]]
    path_index = 1
    path_len = len(parts_path)
    if path_len > 1 and parts_path[1] in exclusion:
        path_index += 1
        if path_len > 2 and parts_path[2] in exclusion:
            path_index += 1
    return parts_path[path_index]


async def user_has_access(request: Request, token: str) -> bool:
    user = await engine.find_one(User, User.access_token == token)
    if user is not None:
        endpnt = endpoint(request)
        for role_id in user.roles:
            role = await engine.find_one(Role, Role.id == role_id)
            for access_id in role.access:
                permis = await engine.find_one(Permission, Permission.id == access_id)
                if endpnt == permis.endpoint and request.method == permis.method:
                    return True
    else:
        raise HTTPException(status_code=401, detail="Неавторизованный пользователь")

    return False


async def verify_token_cookie(request: Request):
    token = request.cookies.get('token')
    if not token:
        raise HTTPException(status_code=401, detail="Неавторизованный пользователь")

    if not await user_has_access(request, token):
        raise HTTPException(status_code=403, detail="Нет прав на операцию")


async def verify_token_header(request: Request):
    raw_token = request.headers.get('Authorization')
    if raw_token is None or raw_token.split(' ')[0] != 'JWT' or len(raw_token) < 2:
        raise HTTPException(status_code=401, detail="Неверный формат токена")

    token = raw_token.split(' ')[1]
    is_secure = await user_has_access(request, token)

    if not is_secure:
        raise HTTPException(status_code=403, detail="Нет прав на операцию")

    try:
        decode_token(token)
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Истек срок действия токена")