import datetime
from typing import Optional
from fastapi import APIRouter, Response, Body, Request, Depends
from fastapi.params import Security, Query
from core.base.schemas.responses import ErrorResponseData, ResponseData
from core.srv.apps.invoices.schemas.body import InvoicesRegisterAddBody
from core.srv.apps.invoices.schemas.data import InvoiceData, InvoicesRegisterData
from core.srv.apps.invoices.schemas.responces import GetInvoicesSuccessResponseData, GetInvoiceSuccessResponseData, \
    GetInvoicesRegistersSuccessResponseData, GetInvoicesRegisterSuccessResponseData
from core.srv.config import LKP_1C_URL
from core.srv.func.func import request_post_to_1c_with_body
from core.srv.security.security import api_key_header
from starlette.exceptions import HTTPException

v1_0 = APIRouter()


@v1_0.get("/", responses={
    200: {"model": GetInvoicesSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
async def api_get_invoices(response: Response,
                           authorization: str = Security(api_key_header),
                           supplier_id: str = Query(None, description="Код поставщика"),
                           date_from: Optional[datetime.date] = Query(None, description="Период с..."),
                           date_to: Optional[datetime.date] = Query(None, description="Период по...")):
    """
    Получает список накладных
    """
    data = [InvoiceData(id='12345678', number=1000000)]
    return GetInvoicesSuccessResponseData(data=data)


@v1_0.get("/{id}", responses={
    200: {"model": GetInvoiceSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
async def api_get_invoice(response: Response,
                          authorization: str = Security(api_key_header),
                          id: str = None):
    """
    Получает данные накладной
    """
    data = InvoiceData(id='12345678', number=1000000)
    return GetInvoiceSuccessResponseData(data=data)


@v1_0.get("/register", responses={
    200: {"model": GetInvoicesRegistersSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
async def api_get_invoices_registers(response: Response,
                                     authorization: str = Security(api_key_header),
                                     id: str = None):
    """
    Получает список реестров накладных
    """
    data = InvoicesRegisterData(id='12345678', number=1000000)
    return GetInvoicesRegistersSuccessResponseData(data=data)


@v1_0.get("/register/{id}", responses={
    200: {"model": GetInvoicesRegisterSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
async def api_get_invoices_register(response: Response,
                                    authorization: str = Security(api_key_header),
                                    id: str = None):
    """
    Получает данные реестра накладных
    """
    data = InvoicesRegisterData(id='12345678', number=1000000)
    return GetInvoicesRegisterSuccessResponseData(data=data)


@v1_0.post("/register",
           responses={
               200: {"model": ResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api invoices applications error"}
           })
async def api_register_add_edit(response: Response, request: Request,
                                body: InvoicesRegisterAddBody = Body(..., embed=True)):
    """
    Сохраняет реестр накладных
    """
    try:
        url = f"{LKP_1C_URL}invoices/register"
        content = await request_post_to_1c_with_body(body.json(), url)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])

    return ResponseData(resultCode=content.get('error'),
                        messages=content.get('messages'),
                        data={'id': content.get('data')})


@v1_0.post("/register/send",
           responses={
               200: {"model": ResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api invoices applications error"}
           })
async def api_register_send(response: Response, request: Request,
                            body: InvoicesRegisterAddBody = Body(..., embed=True)):
    """
    Отправляет реестр накладных на обработку в бухгалтерию
    """
    try:
        url = f"{LKP_1C_URL}invoices/register/send"
        content = await request_post_to_1c_with_body(body.json(), url)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])

    return ResponseData(resultCode=content.get('error'),
                        messages=content.get('messages'),
                        data={'id': content.get('data')})
