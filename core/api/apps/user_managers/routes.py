from typing import List, Optional

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Query, Response, status
from fastapi.exceptions import HTTPException

from core.api.apps.auth.models import User
from core.api.apps.user_managers.containers import UserManagersContainer
from core.api.apps.user_managers.exceptions import UserManagersException
from core.api.apps.user_managers.schemas.responses import (
    CheckUsersResponseScheme,
    NewUserScheme,
    NewUserSupplierResponseScheme,
    UpdateAccessGroupsRequestScheme,
    UpdateAccessPermissionResponseScheme,
    UserAccessGroupsOperationsResponseScheme,
    UserCheckDataScheme,
    UserUpdateResponseSchema,
)
from core.api.apps.user_managers.service_v1 import UserManagersService
from core.base.schemas.responses import ErrorResponseData
from core.srv.dependencies import get_user

v1_0 = APIRouter()


@v1_0.post(
    "/create_users",
    response_model=NewUserSupplierResponseScheme,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponseData, "description": "Api  error"},
        422: {"model": ErrorResponseData},
    },
)
@inject
async def create_users(
    response: Response,
    users_data: List[NewUserScheme],
    service: UserManagersService = Depends(Provide[UserManagersContainer.user_managers_service]),
):
    """
    Запрос на создание новых пользователей
    """
    try:
        await service.create_users_handler(users_data)
    except UserManagersException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return NewUserSupplierResponseScheme(data=users_data)


@v1_0.post(
    "/update_access_groups",
    response_model=UserAccessGroupsOperationsResponseScheme,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponseData, "description": "Api  error"},
        422: {"model": ErrorResponseData},
    },
)
@inject
async def update_user_access_groups(
    response: Response,
    request_body: UpdateAccessGroupsRequestScheme,
    service: UserManagersService = Depends(Provide[UserManagersContainer.user_managers_service]),
):
    """
    Запрос на изменение прав пользователя
    """
    try:
        await service.update_user_access_groups_handler(request_body.data)
    except UserManagersException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return UserAccessGroupsOperationsResponseScheme(data=request_body.data)


@v1_0.post(
    "/update_user",
    response_model=UserUpdateResponseSchema,
    status_code=status.HTTP_201_CREATED,
    responses={
        200: {"model": NewUserSupplierResponseScheme, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api  error"},
        422: {"model": ErrorResponseData},
    },
)
@inject
async def update_user(
    response: Response,
    user_data: NewUserScheme,
    service: UserManagersService = Depends(Provide[UserManagersContainer.user_managers_service]),
):
    """
    Запрос на изменение пользователей(добавления поставщиков)
    """
    try:
        await service.update_user_handler(user_data)
    except UserManagersException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return UserUpdateResponseSchema(data=user_data)


@v1_0.get(
    "/check_users",
    response_model=CheckUsersResponseScheme,
    status_code=status.HTTP_200_OK,
    responses={
        200: {"model": CheckUsersResponseScheme, "description": "OK"},
        400: {"description": "Bad Request - некорректный запрос"},
        404: {"description": "Not Found - контрагент не найден"},
    },
)
@inject
async def check_users(
    supplierId: str = Query(..., description="Код контрагента"),
    user: Optional[User] = Depends(get_user),
    service: UserManagersService = Depends(Provide[UserManagersContainer.user_managers_service]),
):
    """Проверка пользователей по коду контрагента (Customer.code)"""
    try:
        users_data = await service.check_users_handler(supplierId, current_user=user)
    except ValueError as e:
        # Customer не найден - это 404 ошибка
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except UserManagersException as e:
        # Бизнес-логика ошибки - 400
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e.args[0]) if e.args else "Ошибка обработки запроса",
        )
    except Exception as e:
        # Неожиданная ошибка - 500
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Внутренняя ошибка сервера: {str(e)}",
        )

    return CheckUsersResponseScheme(data=users_data)


@v1_0.post(
    "/update_access_permission",
    response_model=UpdateAccessPermissionResponseScheme,
    status_code=status.HTTP_200_OK,
    responses={
        200: {"model": UpdateAccessPermissionResponseScheme, "description": "OK"},
        400: {"model": ErrorResponseData, "description": "Api error"},
    },
)
@inject
async def update_access_permission(
    response: Response,
    users_data: List[UserCheckDataScheme],
    service: UserManagersService = Depends(Provide[UserManagersContainer.user_managers_service]),
):
    """Переключение главного пользователя (только один main_user=true на контрагента)"""
    try:
        updated_users = await service.update_access_permission_handler(users_data)
    except UserManagersException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return UpdateAccessPermissionResponseScheme(result_code=1, messages=list(e.args), data=[])
    except Exception as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return UpdateAccessPermissionResponseScheme(result_code=1, messages=[str(e)], data=[])

    return UpdateAccessPermissionResponseScheme(data=updated_users)
