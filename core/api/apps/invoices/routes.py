import datetime
from typing import Optional, List
from fastapi import APIRouter, Response, Body, Request, Depends, status
from fastapi.params import Security, Query
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.api.apps.invoices.containers import InvoiceContainer
from core.api.apps.invoices.exceptions import InvoicesException
from core.api.apps.invoices.schemas.body import InvoicesRegisterAddBody, InvoicesRegisterEditBody, DocumentsCheckBody
from core.api.apps.invoices.schemas.responces import GetInvoicesSuccessResponseData, GetInvoiceSuccessResponseData, \
    GetInvoicesRegistersSuccessResponseData, GetInvoicesRegisterSuccessResponseData, \
    GetStatusRegisterSuccessResponseData, GetInvoicesStatisticSuccessResponseData, \
    GetInvoicesFiltersSuccessResponseData, GetExcelSuccessResponseData
from core.api.apps.invoices.service_v1 import InvoiceService, RegisterService
from core.srv.services.security.security import api_key_header
from starlette.exceptions import HTTPException
from dependency_injector.wiring import inject, Provide

v1_0 = APIRouter()


@v1_0.get("/filters", responses={
    200: {"model": GetInvoicesFiltersSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
@inject
async def api_get_filters(response: Response,
                          authorization: str = Security(api_key_header),
                          supplier_id: str = Query(None, description="Код поставщика", alias="supplierId"),
                          date_from: Optional[datetime.date] = Query(None, description="Период с...", alias="dateFrom"),
                          date_to: Optional[datetime.date] = Query(None, description="Период по...", alias="dateTo"),
                          error: Optional[bool] = Query(True, description="С ошибками"),
                          payment_date_from: Optional[datetime.date] = Query(None, description="Период с...",
                                                                             alias="paymentDateFrom"),
                          payment_date_to: Optional[datetime.date] = Query(None, description="Период по...",
                                                                           alias="paymentDateTo"),
                          service: InvoiceService = Depends(Provide[InvoiceContainer.invoice_service])):
    """
    Получает списки значений допустимых фильтров
    """
    params = {}

    def add_parameter(name: str, value):
        if value:
            params[name] = value

    add_parameter('paymentDateFrom', str(payment_date_from))
    add_parameter('paymentDateTo', str(payment_date_to))
    try:
        data = await service.get_filters(supplier_id, date_from, date_to, error, params)
    except InvoicesException as e:
        return ErrorResponseData(messages=e.args)

    return GetInvoicesFiltersSuccessResponseData(data=data)


@v1_0.get("/documents/invoices", responses={
    200: {"model": GetInvoicesSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
@inject
async def api_get_invoices(response: Response,
                           authorization: str = Security(api_key_header),
                           supplier_id: str = Query(None, description="Код поставщика", alias="supplierId"),
                           date_from: Optional[datetime.date] = Query(None, description="Период с...",
                                                                      alias="dateFrom"),
                           date_to: Optional[datetime.date] = Query(None, description="Период по...", alias="dateTo"),
                           error: Optional[bool] = Query(True, description="С ошибками"),
                           limit: Optional[int] = Query(None, description="Количество записей"),
                           offset: Optional[int] = Query(None, description="Сдвиг"),
                           sort: Optional[str] = Query(None, description="Поле сортировки"),
                           firms: Optional[str] = Query(None, description="Список организаций"),
                           cities: Optional[str] = Query(None, description="Список городов"),
                           stores: Optional[str] = Query(None, description="Список магазинов"),
                           store_formats: Optional[str] = Query(None, description="Список кодов направлений сети",
                                                                alias="storeFormats"),
                           storages: Optional[str] = Query(None, description="Список складов"),
                           errors: Optional[str] = Query(None, description="Список ошибок"),
                           statuses: Optional[str] = Query(None, description="Список статусов"),
                           payment_date_from: Optional[datetime.date] = Query(None, description="Период с...",
                                                                              alias="paymentDateFrom"),
                           payment_date_to: Optional[datetime.date] = Query(None, description="Период по...",
                                                                            alias="paymentDateTo"),
                           order_number: Optional[str] = Query(None, description="Номер заказа", alias="orderNumber"),
                           number: Optional[str] = Query(None, description="Номер ПН", alias="number"),
                           supplier_invoice_number: Optional[str] = Query(None, description="Номер ТТН",
                                                                          alias="supplierInvoiceNumber"),
                           sum: Optional[str] = Query(None, description="Фильтр по сумме"),
                           supplier_invoice_sum: Optional[str] = Query(None, description="Фильтр по сумме ТТН",
                                                                       alias="supplierInvoiceSum"),
                           service: InvoiceService = Depends(Provide[InvoiceContainer.invoice_service])):
    """
    Получает список накладных
    """
    params = {}

    def add_parameter(name: str, value):
        if value:
            params[name] = value

    add_parameter('limit', limit)
    add_parameter('sort', sort)
    add_parameter('firms', firms)
    add_parameter('cities', cities)
    add_parameter('stores', stores)
    add_parameter('storeFormats', store_formats)
    add_parameter('storages', storages)
    add_parameter('errors', errors)
    add_parameter('statuses', statuses)
    add_parameter('paymentDateFrom', str(payment_date_from))
    add_parameter('paymentDateTo', str(payment_date_to))
    add_parameter('orderNumber', order_number)
    add_parameter('number', number)
    add_parameter('supplierInvoiceNumber', supplier_invoice_number)
    add_parameter('sum', float(sum) if sum else sum)
    add_parameter('supplierInvoiceSum', float(supplier_invoice_sum) if supplier_invoice_sum else supplier_invoice_sum)

    if not offset is None:
        params['offset'] = offset
    try:
        data = await service.get_invoices(supplier_id, date_from, date_to, error, params)
    except InvoicesException as e:
        return ErrorResponseData(messages=e.args)

    return GetInvoicesSuccessResponseData(data=data)


@v1_0.get("/documents/invoices/excel", responses={
    200: {"model": GetExcelSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices excel error"},
})
@inject
async def api_get_invoices_excel(response: Response,
                                 authorization: str = Security(api_key_header),
                                 supplier_id: str = Query(None, description="Код поставщика", alias="supplierId"),
                                 date_from: Optional[datetime.date] = Query(None, description="Период с...",
                                                                            alias="dateFrom"),
                                 date_to: Optional[datetime.date] = Query(None, description="Период по...",
                                                                          alias="dateTo"),
                                 error: Optional[bool] = Query(True, description="С ошибками"),
                                 firms: Optional[str] = Query(None, description="Список организаций"),
                                 cities: Optional[str] = Query(None, description="Список городов"),
                                 stores: Optional[str] = Query(None, description="Список магазинов"),
                                 store_formats: Optional[str] = Query(None, description="Список кодов направлений сети",
                                                                      alias="storeFormats"),
                                 storages: Optional[str] = Query(None, description="Список складов"),
                                 errors: Optional[str] = Query(None, description="Список ошибок"),
                                 statuses: Optional[str] = Query(None, description="Список статусов"),
                                 payment_date_from: Optional[datetime.date] = Query(None, description="Период с...",
                                                                                    alias="paymentDateFrom"),
                                 payment_date_to: Optional[datetime.date] = Query(None, description="Период по...",
                                                                                  alias="paymentDateTo"),
                                 service: InvoiceService = Depends(Provide[InvoiceContainer.invoice_service])):
    """
    Получает отчет excel по ПН
    """
    params = {}

    def add_parameter(name: str, value):
        if value:
            params[name] = value

    add_parameter('firms', firms)
    add_parameter('cities', cities)
    add_parameter('stores', stores)
    add_parameter('storeFormats', store_formats)
    add_parameter('storages', storages)
    add_parameter('errors', errors)
    add_parameter('statuses', statuses)
    add_parameter('paymentDateFrom', str(payment_date_from))
    add_parameter('paymentDateTo', str(payment_date_to))

    try:
        data = await service.get_invoices_excel(supplier_id, date_from, date_to, error, params)
    except InvoicesException as e:
        return ErrorResponseData(messages=e.args)

    return GetExcelSuccessResponseData(data=data)


@v1_0.get("/documents/invoice/excel/{invoice_id}", responses={
    200: {"model": GetExcelSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices excel error"},
})
@inject
async def api_get_invoice_excel(response: Response,
                                authorization: str = Security(api_key_header),
                                invoice_id: str = Query(None, description="id ПН"),

                                service: InvoiceService = Depends(Provide[InvoiceContainer.invoice_service])):
    """
    Получает Счет Фактуру excel по ПН
    """
    try:
        data = await service.get_invoice_excel(invoice_id)
    except InvoicesException as e:
        return ErrorResponseData(messages=e.args)

    headers = {
        "Content-Disposition": "filename=invoice.xlsx",
        "Content-type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    }
    return Response(
        data,
        headers=headers,
        media_type="file/xlsx"
    )


@v1_0.get("/documents/invoices/{id}", responses={
    200: {"model": GetInvoiceSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
@inject
async def api_get_invoice(response: Response,
                          authorization: str = Security(api_key_header),
                          id: str = None,
                          service: InvoiceService = Depends(Provide[InvoiceContainer.invoice_service])):
    """
    Получает данные накладной
    """
    try:
        data = await service.get_invoice(id)
    except InvoicesException as e:
        return ErrorResponseData(messages=e.args)

    return GetInvoiceSuccessResponseData(data=data)


@v1_0.get("/documents/registers", responses={
    200: {"model": GetInvoicesRegistersSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
@inject
async def api_get_invoices_registers(response: Response,
                                     authorization: str = Security(api_key_header),
                                     supplier_id: str = Query(None, description="Код поставщика", alias="supplierId"),
                                     date_from: Optional[datetime.date] = Query(None, description="Период с...",
                                                                                alias="dateFrom"),
                                     date_to: Optional[datetime.date] = Query(None, description="Период по...",
                                                                              alias="dateTo"),
                                     service: RegisterService = Depends(Provide[InvoiceContainer.register_service])):
    """
    Получает список реестров накладных
    """
    try:
        data = await service.get_invoices_registers(supplier_id, date_from, date_to)
    except InvoicesException as e:
        return ErrorResponseData(messages=e.args)

    return GetInvoicesRegistersSuccessResponseData(data=data)


@v1_0.get("/documents/registers/{id}", responses={
    200: {"model": GetInvoicesRegisterSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
@inject
async def api_get_invoices_register(response: Response,
                                    authorization: str = Security(api_key_header),
                                    id: str = None,
                                    service: RegisterService = Depends(Provide[InvoiceContainer.register_service])):
    """
    Получает данные реестра накладных
    """
    try:
        data = await service.get_invoices_register(id)
    except InvoicesException as e:
        return ErrorResponseData(messages=e.args)

    return GetInvoicesRegisterSuccessResponseData(data=data)


@v1_0.get("/statistic/{supplier_id}", responses={
    200: {"model": GetInvoicesStatisticSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
@inject
async def api_get_invoices_statistic(response: Response,
                                     authorization: str = Security(api_key_header),
                                     supplier_id: str = Query(None, description="Код поставщика"),
                                     service: RegisterService = Depends(Provide[InvoiceContainer.register_service])):
    """
    Получает статистику для виджета на главном экране
    """
    try:
        data = await service.get_invoices_statistic(supplier_id)
    except InvoicesException as e:
        return ErrorResponseData(messages=e.args)

    return GetInvoicesStatisticSuccessResponseData(data=data)


@v1_0.post("/documents/registers",
           responses={
               200: {"model": GetInvoicesRegisterSuccessResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api invoices applications error"}
           })
@inject
async def api_register_add(response: Response, request: Request,
                           authorization: str = Security(api_key_header),
                           body: InvoicesRegisterAddBody = Body(...),
                           service: RegisterService = Depends(Provide[InvoiceContainer.register_service])):
    """
    Добавляет реестр накладных
    """
    try:
        dataAdd = await service.add_register(body)
        data = await service.get_invoices_register(dataAdd.id)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except InvoicesException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return GetInvoicesRegisterSuccessResponseData(data=data)


@v1_0.put("/documents/registers/{id}",
          responses={
              200: {"model": GetInvoicesStatisticSuccessResponseData,
                    "description": "OK"},
              400: {"model": ErrorResponseData, "description": "Api invoices applications error"}
          })
@inject
async def api_register_edit(response: Response, request: Request,
                            authorization: str = Security(api_key_header),
                            id: str = None,
                            body: InvoicesRegisterEditBody = Body(...),
                            service: RegisterService = Depends(Provide[InvoiceContainer.register_service])):
    """
    Редактирует реестр накладных
    """
    try:
        dataChg = await service.save_register(body, id)
        data = await service.get_invoices_register(id)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except InvoicesException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return GetInvoicesStatisticSuccessResponseData(data=data)


@v1_0.delete("/documents/registers/{id}", responses={
    200: {"model": SuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
@inject
async def api_register_delete(response: Response, request: Request,
                              authorization: str = Security(api_key_header),
                              id: str = None,
                              service: RegisterService = Depends(Provide[InvoiceContainer.register_service])):
    """
    Удаляет реестр накладных
    """
    try:
        data = await service.delete_register(id)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except InvoicesException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()


@v1_0.post("/documents/registers/{id}/send",
           responses={
               200: {"model": GetStatusRegisterSuccessResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api invoices applications error"}

           })
@inject
async def api_register_send(response: Response, request: Request,
                            authorization: str = Security(api_key_header),
                            id: str = None,
                            service: RegisterService = Depends(Provide[InvoiceContainer.register_service])):
    """
    Отправляет реестр накладных на обработку в бухгалтерию
    """
    try:
        data = await service.send_register(id)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except InvoicesException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return GetStatusRegisterSuccessResponseData(data=data)


@v1_0.post("/documents/check/{register_id}", responses={
    200: {"model": SuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
@inject
async def api_documents_check(response: Response,
                              authorization: str = Security(api_key_header),
                              register_id: str = Query(None, description="id Реестра"),
                              body: DocumentsCheckBody = Body(...),
                              service: RegisterService = Depends(Provide[InvoiceContainer.register_service])):
    """
    Проверяет возможность добавленя ПН в реестр
    """
    try:
        await service.documents_check(register_id, body)
    except InvoicesException as e:
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()
