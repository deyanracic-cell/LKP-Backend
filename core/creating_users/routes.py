from typing import Optional, List

from fastapi import APIRouter, Header
from starlette import status

from core.auth.models import User
from core.base.schemas.responses import SuccessResponseData, ErrorResponseData
from core.creating_users.schemes import NewUserSupplierScheme
from core.srv.db.mongodb import engine

router = APIRouter()


@router.post('/create_users', response_model=SuccessResponseData, status_code=status.HTTP_201_CREATED,
             responses={422: {"model": ErrorResponseData}})
async def create_users(
        users: List[NewUserSupplierScheme],
        authorization: Optional[str] = Header(None, example="JWT access_token"),
):
    """Запрос создание новых пользователей"""
    users_list = [User(**dict(u)) for u in users]
    await engine.save_all(users_list)
    return SuccessResponseData()


@router.put('/edit_user', response_model=SuccessResponseData, status_code=status.HTTP_201_CREATED,
            responses={422: {"model": ErrorResponseData}})
async def edit_user(
        user: NewUserSupplierScheme,
        authorization: Optional[str] = Header(None, example="JWT access_token"),
):
    """Запрос на изменение пользователей(добавления прав)"""
    edited_user = await engine.find_one(User, User.email == user.email)
    edited_user.email = user.email
    edited_user.counterparty_code = user.counterparty_code
    edited_user.password = user.password
    edited_user.full_name = user.full_name
    await engine.save(edited_user)

    return SuccessResponseData()
