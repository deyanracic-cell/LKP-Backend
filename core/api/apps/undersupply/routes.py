from typing import Optional, List
from fastapi import APIRouter, Response, Body, Depends, status
from fastapi import Query, Path
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.api.apps.undersupply.containers import UndersupplyContainer
from core.api.apps.undersupply.exceptions import UndersupplyException
from core.api.apps.undersupply.schemas.body import UndersupplySetStatus, PenaltyRegistryConfirm, PenaltyRegistrySave, \
    UndersupplyUploadFromExcel
from core.api.apps.undersupply.schemas.responses import GetUndersypplyReportActualServiceLevelSuccessResponseData, \
    GetUndersypplyTableSuccessResponseData, GetPenaltyInfoSuccessResponseData, \
    GetPenaltyRegistrySuccessResponseData, GetPaymentSuccessResponseData, GetUndersypplyParamsSuccessResponseData, \
    GetUndersypplyReasonSuccessResponseData, AttachmentsRegistrySuccessResponseData
from core.api.apps.undersupply.service_v1 import UndersupplyService, PenaltyService
from starlette.exceptions import HTTPException
from dependency_injector.wiring import inject, Provide

v1_0 = APIRouter()


@v1_0.get("/reports/actual_service_level/{supplier_id}", responses={
    200: {"model": GetUndersypplyReportActualServiceLevelSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api actual_service error"},
})
@inject
async def api_report_actual_service_level(supplier_id: str = Path(..., description="Код поставщика"),
                                          date_from: str = Query(None, description="Период с...", alias="dateFrom"),
                                          date_to: str = Query(None, description="Период по...", alias="dateTo"),
                                          stores: Optional[str] = Query(None, description="Список магазинов"),
                                          producers: Optional[str] = Query(None, description="Список производителей"),
                                          segments: Optional[str] = Query(None, description="Список сегментов"),
                                          service: UndersupplyService = Depends(
                                              Provide[UndersupplyContainer.undersupply_service])):
    """
    Получает данные отчёта "Актуальный уровень сервиса поставщика
    """
    try:
        data = await service.get_actual_service_level(supplier_id, date_from, date_to, stores, producers, segments)
    except UndersupplyException as e:
        return ErrorResponseData(messages=e.args)

    return GetUndersypplyReportActualServiceLevelSuccessResponseData(data=data)


@v1_0.get("/supplier/tablecomposition/{supplier_id}/{status}/{date_from}/{date_to}", responses={
    200: {"model": GetUndersypplyTableSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api undersupply table error"},
})
@inject
async def api_undersupply_table(supplier_id: str = Path(..., description="Код поставщика"),
                                status: str = Path(..., description="Фильтр по статусу"),
                                date_from: str = Path(..., description="Период с..."),
                                date_to: str = Path(..., description="Период по..."),
                                limit: Optional[int] = Query(1000000, description="Количество записей"),
                                offset: Optional[int] = Query(0, description="Сдвиг"),
                                sort: Optional[str] = Query(None, description="Поле сортировки"),
                                stores: Optional[str] = Query(None, description="Список магазинов"),
                                producers: Optional[str] = Query(None, description="Список производителей"),
                                name: Optional[str] = Query(None, description="Наименование товара"),
                                code: Optional[str] = Query(None, description="Код товара"),
                                order_number: Optional[str] = Query(None, description="Номер заказа",
                                                                    alias='orderNumber'),
                                ttn_number: Optional[str] = Query(None, description="Номер ТТН", alias='ttnNumber'),
                                service: UndersupplyService = Depends(
                                    Provide[UndersupplyContainer.undersupply_service])):
    """
    Получает состав таблицы рабочего стола поставщика
    """
    try:
        data = await service.get_undersupply_table(supplier_id, status, date_from, date_to, limit, offset, sort, stores,
                                                   producers, name, code, order_number, ttn_number)
    except UndersupplyException as e:
        return ErrorResponseData(messages=e.args)

    return GetUndersypplyTableSuccessResponseData(data=data)


@v1_0.get("/excel/supplier/{state}/{supplier_id}/{stores_code}/{wares_code}/{order_code}/{order_date}", responses={
    200: {"description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api excel supplier error"},
})
@inject
async def api_undersupply_to_excel(state: str = Path(..., description=""),
                                   supplier_id: str = Path(..., description="Код поставщика"),
                                   stores_code: str = Path(..., description="Список магазинов"),
                                   wares_code: str = Path(..., description="Список товаров"),
                                   order_code: str = Path(..., description="Код заказа"),
                                   order_date: str = Path(..., description="Дата заказа"),
                                   service: UndersupplyService = Depends(
                                       Provide[UndersupplyContainer.undersupply_service])):
    """
    Выгрузить данные рабочего стола недопоставок(Менеджер)
    """
    try:
        data = await service.get_undersupply_excel(state, supplier_id, stores_code, wares_code, order_code, order_date)
    except UndersupplyException as e:
        return ErrorResponseData(messages=e.args)

    headers = {
        "Content-Disposition": "filename=undersupply.xlsx",
        "Content-type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    }
    return Response(
        data,
        headers=headers,
        media_type="file/xlsx"
    )


@v1_0.get(
    "/operations/batch/parameters/{order_num}/{order_date}/{nom_code}/{state}/{arrive_date}/{date_from}/{date_to}",
    responses={200: {"model": GetUndersypplyParamsSuccessResponseData, "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api undersupply params error"},
               })
@inject
async def api_undersupply_params(order_num: str = Path(..., description=""),
                                 order_date: str = Path(..., description=""),
                                 nom_code: str = Path(..., description=""),
                                 state: str = Path(..., description=""),
                                 arrive_date: str = Path(..., description=""),
                                 date_from: str = Path(..., description="Период с..."),
                                 date_to: str = Path(..., description="Период по..."),
                                 service: UndersupplyService = Depends(
                                     Provide[UndersupplyContainer.undersupply_service])):
    """
    Получает параметры групповой операции
    """
    try:
        data = await service.get_undersupply_params(order_num, order_date, nom_code, state, arrive_date, date_from,
                                                    date_to)
    except UndersupplyException as e:
        return ErrorResponseData(messages=e.args)

    return GetUndersypplyParamsSuccessResponseData(data=data)


@v1_0.get("/reason/all",
          responses={200: {"model": GetUndersypplyReasonSuccessResponseData, "description": "OK"},
                     400: {"model": ErrorResponseData, "description": "Api reason all error"}})
@inject
async def api_reason_all(service: UndersupplyService = Depends(Provide[UndersupplyContainer.undersupply_service])):
    """
    Получает причину недопоставки
    """
    try:
        data = await service.get_reason_all()
    except UndersupplyException as e:
        return ErrorResponseData(messages=e.args)

    return GetUndersypplyReasonSuccessResponseData(data=data)


@v1_0.post("/order/status",
           responses={
               200: {"model": SuccessResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api set status error"}
           })
@inject
async def api_set_status(response: Response,
                         body: UndersupplySetStatus = Body(...),
                         service: UndersupplyService = Depends(Provide[UndersupplyContainer.undersupply_service])):
    """
    Поменять статус заказа
    """
    try:
        await service.set_status(body)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except UndersupplyException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()


@v1_0.post("/excel/upload",
           responses={
               200: {"model": SuccessResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api excel upload error"}
           })
@inject
async def upload_undersupply_from_excel(response: Response,
                                        body: UndersupplyUploadFromExcel = Body(...),
                                        service: UndersupplyService = Depends(
                                            Provide[UndersupplyContainer.undersupply_service])):
    """
    Загрузить информацию о недопоставках из excel
    """
    try:
        await service.upload_from_excel(body)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except UndersupplyException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()


@v1_0.get("/penalty/information/supplier/{supplier_id}", responses={
    200: {"model": GetPenaltyInfoSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api penalty error"},
})
@inject
async def api_get_penalty(supplier_id: str = Path(..., description="Код поставщика"),
                          service: PenaltyService = Depends(Provide[UndersupplyContainer.penalty_service])):
    """
    Получает уведомление о штрафах поставщику
    """
    try:
        data = await service.get_penalty(supplier_id)
    except UndersupplyException as e:
        return ErrorResponseData(messages=e.args)

    return GetPenaltyInfoSuccessResponseData(data=data)


@v1_0.get("/penalty/registry/supplier/{supplier_id}/{date_from}/{date_to}", responses={
    200: {"model": GetPenaltyRegistrySuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api registry error"},
})
@inject
async def api_get_registry(supplier_id: str = Path(..., description="Код поставщика"),
                           date_from: str = Path(..., description="Период с..."),
                           date_to: str = Path(..., description="Период по..."),
                           segments: Optional[str] = Query(None, description="Список сегментов"),
                           producers: Optional[str] = Query(None, description=""),
                           store_formats: Optional[str] = Query(None, description="", alias="storeFormats"),
                           is_promo: Optional[bool] = Query(None, description="", alias="isPromo"),
                           manager_solutions: Optional[str] = Query(None, description="", alias="managerSolutions"),
                           service: PenaltyService = Depends(Provide[UndersupplyContainer.penalty_service])):
    """
    Получает состав реестра штрафов поставщика
    """
    try:
        data = await service.get_registry(
            supplier_id,
            date_from,
            date_to,
            segments,
            producers,
            store_formats,
            is_promo,
            manager_solutions

        )
    except UndersupplyException as e:
        return ErrorResponseData(messages=e.args)

    return GetPenaltyRegistrySuccessResponseData(data=data)


@v1_0.get("/penalty/supplier/paymentoptions", responses={
    200: {"model": GetPaymentSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api get payments options error"},
})
@inject
async def api_get_payment(service: PenaltyService = Depends(Provide[UndersupplyContainer.penalty_service])):
    """
    Получает значения перечисления "ВариантыОплатыШтрафа"
    """
    try:
        data = await service.get_payment()
    except UndersupplyException as e:
        return ErrorResponseData(messages=e.args)

    return GetPaymentSuccessResponseData(data=data)


@v1_0.post("/penalty/registry/supplier/confirm",
           responses={
               200: {"model": SuccessResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api confirm registry error"}
           })
@inject
async def api_confirm_registry(response: Response,
                               body: List[PenaltyRegistryConfirm] = Body(...),
                               service: PenaltyService = Depends(Provide[UndersupplyContainer.penalty_service])):
    """
    Сформировать счет на оплату
    """
    try:
        await service.confirm_registry(body)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except UndersupplyException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()


@v1_0.post("/penalty/registry/supplier/save",
           responses={
               200: {"model": SuccessResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api save registry error"}
           })
@inject
async def api_save_registry(response: Response,
                            body: List[PenaltyRegistrySave] = Body(...),
                            service: PenaltyService = Depends(Provide[UndersupplyContainer.penalty_service])):
    """
    Записать изменения формы реестра штрафов поставщика
    """
    try:
        await service.save_registry(body)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except UndersupplyException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return SuccessResponseData()


@v1_0.get("/penalty/registry/attachments/{supplier_id}/{date}/{segment}", responses={
    200: {"model": AttachmentsRegistrySuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_attachments(response: Response,
                          supplier_id: str = Path(..., description="Код поставщика"),
                          date: str = Path(..., description="Дата"),
                          segment: str = Path(..., description="Сегмент"),
                          service: PenaltyService = Depends(Provide[UndersupplyContainer.penalty_service])):
    """
    Получает отчеты по штрафам
    """
    try:
        data = await service.get_attachments(supplier_id, segment, date)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except UndersupplyException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return AttachmentsRegistrySuccessResponseData(data=data)
