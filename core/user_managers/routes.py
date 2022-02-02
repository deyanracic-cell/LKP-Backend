from typing import List
from fastapi import APIRouter
from starlette import status
from core.base.schemas.responses import ErrorResponseData
from core.user_managers.schemes import NewUserEmailScheme, NewUserSupplierResponseScheme, UserUpdateResponseSchema, \
    NewUserScheme, UserAccessGroupsOperationsScheme, UserAccessGroupsOperationsResponseScheme
from core.user_managers.handlers import create_users_handler, update_user_handler, update_user_access_groups_handler

router = APIRouter()


@router.post('/create_users', response_model=NewUserSupplierResponseScheme, status_code=status.HTTP_201_CREATED,
             responses={422: {"model": ErrorResponseData}})
async def create_users(
        users_data: List[NewUserScheme],
):
    """
    Запрос на создание новых пользователей
    """
    await create_users_handler(users_data)
    return NewUserSupplierResponseScheme(data=users_data)


@router.put('/update_access_groups', response_model=UserAccessGroupsOperationsResponseScheme,
            status_code=status.HTTP_201_CREATED,
            responses={422: {"model": ErrorResponseData}})
async def update_user_access_groups(
        access_groups_data: UserAccessGroupsOperationsScheme,
):
    """
    Запрос на изменение прав пользователя
    """
    await update_user_access_groups_handler(access_groups_data)
    return UserAccessGroupsOperationsResponseScheme(data=access_groups_data)


@router.put('/update_user', response_model=UserUpdateResponseSchema, status_code=status.HTTP_201_CREATED,
            responses={422: {"model": ErrorResponseData}})
async def update_user(
        user_data: NewUserScheme,
):
    """
    Запрос на изменение пользователей(добавления поставщиков)
    """

    await update_user_handler(user_data)
    return UserUpdateResponseSchema(data=user_data)
