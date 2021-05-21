from fastapi import Request, Header
from core.auth.models import User, Role, Permission
from core.srv.db.mongodb import engine
from core.srv.security.token import decode_token, ExpiredSignatureError
from starlette.exceptions import HTTPException


# TODO: Сделать обновление связанных моделей при изменении
async def verify_token_cookie(request: Request):
    is_secure = False
    try:
        token = request.cookies['token']
        user = await engine.find_one(User, User.access_token == token)
        if user is not None:
            for role_id in user.roles:
                role = await engine.find_one(Role, Role.id == role_id)
                for access_id in role.access:
                    permis = await engine.find_one(Permission, Permission.id == access_id)
                    if request.url.path.split('/')[1] == permis.endpoint and request.method == permis.method:
                        is_secure = True
    except KeyError:
        raise HTTPException(status_code=401, detail="Неавторизованный пользователь")
    if not is_secure:
        raise HTTPException(status_code=403, detail="Нет прав на операцию")


async def verify_token_header(request: Request):
    is_secure = False
    try:
        raw_token = request.headers['Authorization']
        if raw_token.split(' ')[0] != 'JWT':
            raise HTTPException(status_code=401, detail="Неверный формат токена")
        token = raw_token.split(' ')[1]
        user = await engine.find_one(User, User.access_token == token)
        if user is not None:
            for role_id in user.roles:
                role = await engine.find_one(Role, Role.id == role_id)
                for access_id in role.access:
                    permis = await engine.find_one(Permission, Permission.id == access_id)
                    parts_path = request.url.path.split('/')
                    path_index = 2 if parts_path[1] == 'api' and len(parts_path) > 1 else 1
                    if parts_path[path_index] == permis.endpoint and request.method == permis.method:
                        is_secure = True
        else:
            raise HTTPException(status_code=401, detail="Неавторизованный пользователь")
    except KeyError:
        raise HTTPException(status_code=401, detail="Проблема с токеном")
    try:
        decode_token(token)
        print("Token is still valid and active")
    except ExpiredSignatureError:
        print("Token expired. Get new one")
        raise HTTPException(status_code=401, detail="Истек срок действия токена")
    if not is_secure:
        raise HTTPException(status_code=403, detail="Нет прав на операцию")
