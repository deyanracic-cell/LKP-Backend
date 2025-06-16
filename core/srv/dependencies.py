from dependency_injector.wiring import Provide, inject
from fastapi import Depends, HTTPException, Security
from starlette import status

from core.srv.security.security import api_key_header
from core.srv.services.security.exceptions import BaseSecurityException
from core.srv.services.users.containers import UsersAppContainer
from core.srv.services.users.services.user import UserService


@inject
async def get_user(
    authorization: str = Security(api_key_header),
    user_service: UserService = Depends(Provide[UsersAppContainer.user_service]),
):
    """Получить пользователя"""
    try:
        if not authorization:
            return
        return await user_service.get_user_by_full_token(full_token=authorization)
    except BaseSecurityException:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный токен")
