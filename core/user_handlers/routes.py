from typing import List

from fastapi import APIRouter
from starlette import status

from core.base.schemas.responses import SuccessResponseData, ErrorResponseData
from core.user_handlers.schemes import NewUserSupplierScheme, NewUserSupplierResponseScheme
from core.user_handlers.services import update_user_service
from core.user_handlers.user_handlers import UserSuppliersDBHandler

router = APIRouter()


@router.post('/create_users', response_model=NewUserSupplierResponseScheme, status_code=status.HTTP_201_CREATED,
             responses={422: {"model": ErrorResponseData}})
async def create_users(
        users_data: List[NewUserSupplierScheme],
):
    """Запрос на создание новых пользователей"""
    user_suppliers_db_handler = UserSuppliersDBHandler(_users_data=users_data)
    await user_suppliers_db_handler.create_users()
    return NewUserSupplierResponseScheme(data=[])


@router.put('/update_user', response_model=SuccessResponseData, status_code=status.HTTP_201_CREATED,
            responses={422: {"model": ErrorResponseData}})
async def update_user(
        user_data: NewUserSupplierScheme,
):
    """Запрос на изменение пользователей(добавления прав)"""
    user_suppliers_db_handler = UserSuppliersDBHandler(_user_data=user_data)
    user_suppliers_db_handler.change_suppliers_user()

    user = await update_user_service(user_data)
    return SuccessResponseData(data=user)
