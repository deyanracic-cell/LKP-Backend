from functools import wraps
from typing import Any, Awaitable, Callable

from core.api.apps.auth.models import User
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


def update_user_guid_before_call(func: Callable) -> Callable[..., Awaitable[Any]]:
    @wraps(func)
    async def wrapper(self, *args, **kwargs):
        user = next((arg for arg in list(args) + list(kwargs.values()) if isinstance(arg, User)), None)

        if user:
            if user.UUID == "" or not user.UUID:
                raise AttributeError("У пользователя не заполнен идентификатор 1с")
            client = getattr(self, "_client1c", None)
            if not isinstance(client, AbstractClient1c):
                raise AttributeError("Экземпляр не содержит _client1c или он не является AbstractClient1c")
            client.update_user_guid(str(user.UUID))

        return await func(self, *args, **kwargs)

    return wrapper
