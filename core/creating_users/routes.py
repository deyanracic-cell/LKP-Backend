from typing import Optional

from fastapi import APIRouter, Header
from starlette import status

from core.base.schemas.responses import SuccessResponseData, ErrorResponseData
from core.creating_users.schemes import NewUserSupplierScheme

router = APIRouter()


@router.post('/', response_model=SuccessResponseData, status_code=status.HTTP_201_CREATED,
             responses={422: {"model": ErrorResponseData}})
async def add_products_in_cart(
        user: NewUserSupplierScheme,
        authorization: Optional[str] = Header(None, example="JWT access_token"),
):
    """
    Запрос для добавления товаров в корзину
    """

    return SuccessResponseData()


@router.put('/', response_model=SuccessResponseData, responses={422: {"model": ErrorResponseData}})
async def update_cart_products(
        user: NewUserSupplierScheme,
        authorization: Optional[str] = Header(None, example="JWT access_token"),
):
    """
    Запрос для обновления товаров в корзине
    """
    return SuccessResponseData()
