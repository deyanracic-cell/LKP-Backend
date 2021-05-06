from fastapi import Header, Request
from starlette.exceptions import HTTPException

from core.auth.models import Permission, Role, User
from core.srv.db.mongodb import engine
from core.srv.security.token import ExpiredSignatureError, decode_token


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
    """
    Проверка прав доступа по токену. Вернет ошибку или true
    """
    is_secure = False
    try:
        raw_token = request.headers['Authorization']
        token = raw_token.split(' ')[1]
        user = await engine.find_one(User, User.access_token == token)
        if user is not None:
            for role_id in user.roles:
                role = await engine.find_one(Role, Role.id == role_id)
                for access_id in role.access:
                    print('access_id', access_id)
                    permis = await engine.find_one(Permission, Permission.id == access_id)
                    print('permis', permis)
                    if request.url.path.split('/')[1] == permis.endpoint and request.method == permis.method:
                        is_secure = True

                    is_secure = True
                    """!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!"""
        else:
            raise HTTPException(status_code=401, detail="Неавторизованный пользователь")
    except KeyError:
        raise HTTPException(status_code=401, detail="Неавторизованный пользователь")
    decode_token(token)
    if not is_secure:
        raise HTTPException(status_code=403, detail="Нет прав на операцию")

