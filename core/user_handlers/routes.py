from typing import List

from fastapi import APIRouter
from starlette import status

from core.base.schemas.responses import ErrorResponseData
from core.srv.db.mongodb import engine
from core.user_handlers.models import AccessGroup
from core.user_handlers.schemes import NewUserEmailScheme, NewUserSupplierResponseScheme, UserUpdateResponseSchema, \
    NewUserScheme, UserAccessGroupsOperationsScheme, UserAccessGroupsOperationsResponseScheme
from core.user_handlers.sevices import create_users_service, update_user_service, update_user_access_groups_service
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
    await create_users_service(users_data)
    return NewUserSupplierResponseScheme(data=users_data)


@router.put('/update_user', response_model=UserUpdateResponseSchema, status_code=status.HTTP_201_CREATED,
            responses={422: {"model": ErrorResponseData}})
async def update_user(
        user_data: NewUserEmailScheme,
):
    """
    Запрос на изменение пользователей(добавления поставщиков)
    """

    await update_user_service(user_data)
    return UserUpdateResponseSchema(data=user_data)


@router.put('/update_access_groups', response_model=UserAccessGroupsOperationsResponseScheme,
            status_code=status.HTTP_201_CREATED,
            responses={422: {"model": ErrorResponseData}})
async def update_user_access_groups(
        access_groups_data: UserAccessGroupsOperationsScheme,
):
    """
    Запрос на изменение прав пользователя
    """
    await update_user_access_groups_service(access_groups_data)
    return UserAccessGroupsOperationsResponseScheme(data=access_groups_data)
