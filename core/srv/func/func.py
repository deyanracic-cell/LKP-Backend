import datetime
from typing import Any, Union

from dependency_injector.wiring import Provide
from fastapi import FastAPI
from functools import wraps
from bson import ObjectId
import stringcase
from odmantic import Model
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from core.api.apps.auth.models import User
from core.base.models import UserSendedSmsResult
from core.srv.db.mongodb import engine
from core.srv.config import AUTHORIZED_ZONE, AUTHORIZED_PATH
from fastapi import status
from core.srv.func.http_client import AsyncBaseApi
from core.srv.services.security.containers import SecurityAppContainer
from core.srv.services.security.services.user_security import UserSecurityService
from core.srv.services.users.containers import UsersAppContainer
from core.srv.services.users.services.user import UserService

async_api_client = AsyncBaseApi()


def handle_errors(code):
    if code == status.HTTP_404_NOT_FOUND:
        raise HTTPException(status_code=404, detail="Not found")
    elif code == status.HTTP_500_INTERNAL_SERVER_ERROR:
        raise HTTPException(status_code=500, detail="непредвиденная ошибка")


async def get_user(request: Request = None, raw_token=None):
    if not raw_token:
        raw_token = request.headers.get('Authorization')
    try:
        token = raw_token.split(' ')[1]
    except Exception:
        raise HTTPException(status_code=401, detail="неавторизованный пользователь")
    user = await engine.find_one(User, User.access_token == token)
    return user


async def get_user_legitim(request: Request = None, raw_token=None):
    if not raw_token:
        raw_token = request.headers.get('Authorization')
    try:
        token = raw_token.split(' ')[1]
    except Exception:
        raise HTTPException(status_code=401, detail="неавторизованный пользователь")
    pipeline = [
        {
            "$match": {"access_token": token}
        },
        {
            "$lookup": {
                "from": "legitimacy",
                "let": {"chk_leg": "$chk_legitimacy"},
                "pipeline": [
                    {"$match": {"enabled": {"$eq": True}}},
                    {"$addFields": {"id": {"$convert": {"input": "$_id", "to": "string"}}}},
                    {"$addFields": {"check": {"$in": ["$id", "$$chk_leg.id"]}}},
                    {"$match": {"check": {"$eq": False}}},
                    {"$project": {"_id": 0}},
                    {"$sort": {"priority": 1}}
                ],
                "as": "obj_legitimacy"
            }
        },
        {"$addFields": {"need_chk_legitimacy": {"$in": [False, "$obj_legitimacy.check"]}}}
    ]
    # в obj_legitimacy выводим только те пункты, которые пользователь не подтвердил
    collection = engine.get_collection(User)
    data = []
    async for user in collection.aggregate(pipeline):
        data.append(User.parse_doc(user))
    return data[0] if len(data) != 0 else None


def to_object_id(id: str) -> Union[ObjectId, None]:
    try:
        return ObjectId(id)
    except:
        return None


async def delete_user_sended_sms_result() -> None:
    """
    Удалить записи старше одного дня
    """
    collection = engine.get_collection(UserSendedSmsResult)
    del_date = datetime.datetime.now() - datetime.timedelta(days=1)
    await collection.delete_many({'date': {'$lte': del_date}})


class PermissionUtils:
    user_service: UserService = Provide[UsersAppContainer.user_service]
    user_security_service: UserSecurityService = Provide[SecurityAppContainer.user_security_service]

    @classmethod
    def permission(cls, perm, method):
        """
        Декоратор для проверки прав у пользователя на роутер
        """

        def get_result(call_next):
            @wraps(call_next)
            async def wrapper(*args, **kwargs):
                user = None
                if 'user' in kwargs:
                    user = kwargs['user']
                if user is None:
                    if 'authorization' in kwargs:
                        user = await cls.user_service.get_user_by_full_token(full_token=kwargs["authorization"])
                    elif 'request' in kwargs:
                        token = kwargs['request'].cookies.get('token')

                        try:
                            user = await cls.user_security_service.get_user_by_token(token=token)
                        except Exception:
                            user = None

                has_access = await cls.user_security_service.has_access(user=user, endpoint=perm, method=method)
                if not has_access:
                    if 'request' in kwargs:
                        kwargs['request'].state.error = "Нет прав на операцию"
                    response = JSONResponse(status_code=401, content={"error": "Нет прав на операцию"})
                else:
                    response = await call_next(*args, **kwargs)
                return response

            return wrapper

        return get_result


def authorized_path_append(app: FastAPI) -> None:
    """
    Добавляем пути роутов, которые нуждаются в атворизации чеез админку
    """

    for route in app.routes:
        if hasattr(route, 'tags') and AUTHORIZED_ZONE in route.tags:
            AUTHORIZED_PATH.append(route.path_regex)


async def get_item_user(request):
    userlogin = request.cookies.get('userlogin')
    user = await get_user_from_login(userlogin)
    return user


def keys_to_camelcase(data: Union[list, dict, Model]) -> Any:
    """
    Функция для преобразования snake_case в camelCase
    """
    if not isinstance(data, (list, dict, Model)):
        if isinstance(data, ObjectId):
            return str(data)
        else:
            return data
    if isinstance(data, list):
        res = [keys_to_camelcase(item) for item in data]
        return res
    if isinstance(data, dict):
        for key in list(data):
            data[stringcase.camelcase(key)] = keys_to_camelcase(data.pop(key))
        return data
    if isinstance(data, Model):
        return keys_to_camelcase(data.dict())


def camel_case(func):
    """
    Декоратор для преобразования response из snake_case в camelCase
    """

    @wraps(func)
    async def wrapper(*args, **kwargs):
        result = await func(*args, **kwargs)
        return keys_to_camelcase(result)

    return wrapper


async def get_user_from_login(login):
    user = await engine.find_one(User, User.login == login.lower())
    return user


def get_client_ip(request) -> str:
    forwarded_for: str = request.headers['x-forwarded-for']\
        if 'x-forwarded-for' in request.headers else request.client.host
    client_ip = forwarded_for.split(", ")

    return client_ip[0]
