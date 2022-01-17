from typing import List

from fastapi import APIRouter
from starlette import status

from core.base.schemas.responses import SuccessResponseData, ErrorResponseData
from core.user_handlers.schemes import NewUserEmailScheme, NewUserSupplierResponseScheme, NewUserScheme, \
    UserPermissionsScheme
from core.user_handlers.user_handlers import UserDBHandler

router = APIRouter()


@router.post('/create_users', response_model=NewUserSupplierResponseScheme, status_code=status.HTTP_201_CREATED,
             responses={422: {"model": ErrorResponseData}})
async def create_users(
        users_data: List[NewUserScheme],
):
    """
    Запрос на создание новых пользователей
    """

    user_suppliers_db_handler = UserDBHandler(
        _users_data=[NewUserEmailScheme(**dict(user_data)) for user_data in users_data])
    await user_suppliers_db_handler.create_users()
    return NewUserSupplierResponseScheme(data=users_data)


@router.put('/update_user', response_model=SuccessResponseData, status_code=status.HTTP_201_CREATED,
            responses={422: {"model": ErrorResponseData}})
async def update_user(
        user_data: NewUserScheme,
):
    """
    Запрос на изменение пользователей(добавления прав)
    """

    user_suppliers_db_handler = UserDBHandler(_user_data=NewUserEmailScheme(**dict(user_data)))
    await user_suppliers_db_handler.update_user()
    return SuccessResponseData(data=user_data)


@router.put('/update_user', response_model=SuccessResponseData, status_code=status.HTTP_201_CREATED,
            responses={422: {"model": ErrorResponseData}})
async def update_user_permissions(
        user_data: UserPermissionsScheme,
):
    """
    Запрос на изменение пользователей(добавления прав)
    """

    user_suppliers_db_handler = UserDBHandler(_user_data=NewUserEmailScheme(**dict(user_data)))
    await user_suppliers_db_handler.update_user()
    return SuccessResponseData(data=user_data)
