from fastapi import APIRouter, Response, Body, Depends, status
from starlette.exceptions import HTTPException
from fastapi.params import Query, Path
from core.base.schemas.responses import ErrorResponseData
from core.api.apps.price_change.containers import PriceChangeContainer
from core.api.apps.price_change.exceptions import PriceChangeException
from core.api.apps.price_change.schemas.body import PriceChangeApplicationAdd, PriceChangeApplicationAttachmentsAdd, \
    PriceChangeApplicationData, PriceChangeApplicationReApproveData, IDBody, PriceChangeApplicationSendToApproveData
from core.api.apps.price_change.schemas.responses import WaresGroupsSuccessResponseData, \
    ApplicationsSuccessResponseData, ExcelSuccessResponseData, WaresGroupListWaresSuccessResponseData, \
    DirectionsSuccessResponseData, IdSuccessResponseData, WaresHistorySuccessResponseData, \
    ApplicationGetSuccessResponseData, WaresListExcelSuccessResponseData, ApplicationAttachmentsSuccessResponseData, \
    WaresRulesSuccessResponseData, PriceApplicationsStatisticsSuccessResponseData
from core.api.apps.price_change.service_v1 import PriceChangeService
from dependency_injector.wiring import inject, Provide

v1_0 = APIRouter()


@v1_0.get("/wares_groups/{supplier_id}", responses={
    200: {"model": WaresGroupsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_wares_groups(supplier_id: str = Path(..., description="Код поставщика"),
                           show_disabled: bool = Query(None, description="Показать неактивные",
                                                       alias="showDisabled"),
                           service: PriceChangeService = Depends(
                               Provide[PriceChangeContainer.price_change_service])):
    """
    Получает доступные сегменты поставщика с датой последней переоценки
    """
    try:
        data = await service.get_wares_groups(supplier_id, show_disabled)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return WaresGroupsSuccessResponseData(data=data)


@v1_0.get("/applications/{supplier_id}", responses={
    200: {"model": ApplicationsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_applications(supplier_id: str = Path(..., description="Код поставщика"),
                           application_id: str = Query(None, description="Идентификатор заявки",
                                                       alias="applicationId"),
                           service: PriceChangeService = Depends(Provide[PriceChangeContainer.price_change_service])):
    """
    Получает список заявок на переоценку
    """
    try:
        data = await service.get_applications(supplier_id, application_id)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationsSuccessResponseData(data=data)


@v1_0.get("/excel/{supplier_id}/{wares_group}", responses={
    200: {"model": ExcelSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_excel(supplier_id: str = Path(..., description="Код поставщика"),
                    wares_group: str = Path(..., description="Товарная группа"),
                    service: PriceChangeService = Depends(Provide[PriceChangeContainer.price_change_service])):
    """
    Получает отчет excel
    """
    try:
        data = await service.get_excel(supplier_id, wares_group)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return ExcelSuccessResponseData(data=data)


@v1_0.get("/wares_list/{supplier_id}/{wares_group}", responses={
    200: {"model": WaresGroupListWaresSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_wares_group_list_wares(supplier_id: str = Path(..., description="Код поставщика"),
                                     wares_group: str = Path(..., description="Товарная группа"),
                                     activity: bool = Query(None, description="Только активные товары",
                                                            alias="activity"),
                                     searched_wares: str = Query(None, description="Поиск товара по ШК/артикулу",
                                                                 alias="searchedWares"),
                                     service: PriceChangeService = Depends(
                                         Provide[PriceChangeContainer.price_change_service])):
    """
    Получает список товаров прайс-листа
    """
    try:
        data = await service.get_wares_group_list_wares(supplier_id, wares_group, activity, searched_wares)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return WaresGroupListWaresSuccessResponseData(data=data)


@v1_0.get("/directions", responses={
    200: {"model": DirectionsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_directions(service: PriceChangeService = Depends(
    Provide[PriceChangeContainer.price_change_service])):
    """
    Получает список форматов магазинов (при создании заявок)
    """
    try:
        data = await service.get_directions()
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return DirectionsSuccessResponseData(data=data)


@v1_0.get("/application/{application_id}",
          responses={
              200: {"model": ApplicationGetSuccessResponseData,
                    "description": "OK"},
              400: {"model": ErrorResponseData, "description": "Api price change application get error"}

          })
@inject
async def api_application_get(response: Response,
                              application_id: str = Path(..., description="Идентификатор заявки"),
                              activity: bool = Query(None, description="Только активные товары",
                                                     alias="activity"),
                              searched_wares: str = Query(None, description="Поиск товара по ШК/артикулу",
                                                          alias="searchedWares"),
                              service: PriceChangeService = Depends(
                                  Provide[PriceChangeContainer.price_change_service])):
    """
    Получает заявку на изменение цен прайса
    """
    try:
        data = await service.get_application(application_id, activity, searched_wares)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except PriceChangeException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return ApplicationGetSuccessResponseData(data=data)


@v1_0.post("/application",
           responses={
               200: {"model": ApplicationsSuccessResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api price change application add error"}

           })
@inject
async def api_application_add(response: Response,
                              body: PriceChangeApplicationAdd = Body(...),
                              service: PriceChangeService = Depends(
                                  Provide[PriceChangeContainer.price_change_service])):
    """
    Сохраняет заявку на изменение цен прайса
    """
    try:
        application_id = await service.application_add(body)
        data = await service.get_applications(body.supplier_code, application_id.id)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except PriceChangeException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return ApplicationsSuccessResponseData(data=data)


@v1_0.put("/application/{application_id}",
          responses={
              200: {"model": ApplicationsSuccessResponseData,
                    "description": "OK"},
              400: {"model": ErrorResponseData, "description": "Api price change application add error"}

          })
@inject
async def api_application_chg(response: Response,
                              application_id: str = Path(..., description="Идентификатор заявки"),
                              body: PriceChangeApplicationAdd = Body(...),
                              service: PriceChangeService = Depends(
                                  Provide[PriceChangeContainer.price_change_service])):
    """
    редактирует заявку на изменение цен прайса
    """
    try:
        await service.application_chg(application_id, body)
        data = await service.get_applications(body.supplier_code, application_id)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except PriceChangeException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return ApplicationsSuccessResponseData(data=data)


@v1_0.get("/wares/history/{supplier_id}/{wares}/{wares_group}", responses={
    200: {"model": WaresHistorySuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_wares_history(supplier_id: str = Path(..., description="Код поставщика"),
                            wares: str = Path(..., description="Номенклатура"),
                            wares_group: str = Path(..., description="Прайс лист"),
                            service: PriceChangeService = Depends(
                                Provide[PriceChangeContainer.price_change_service])):
    """
    Получает историю изменения цены у номенклатуры
    """
    try:
        data = await service.get_wares_history(supplier_id, wares, wares_group)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return WaresHistorySuccessResponseData(data=data)


@v1_0.get("/wares/history/excel/{supplier_id}/{wares}/{wares_group}", responses={
    200: {"model": ExcelSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_wares_history_excel(supplier_id: str = Path(..., description="Код поставщика"),
                                  wares: str = Path(..., description="Номенклатура"),
                                  wares_group: str = Path(..., description="Прайс лист"),
                                  service: PriceChangeService = Depends(
                                      Provide[PriceChangeContainer.price_change_service])):
    """
    Получает excel историю изменения цены у номенклатуры
    """
    try:
        data = await service.get_wares_history_excel(supplier_id, wares, wares_group)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return ExcelSuccessResponseData(data=data)


@v1_0.post("/application/excel/upload/{supplier_id}/{wares_group}",
           responses={
               200: {"model": WaresListExcelSuccessResponseData,
                     "description": "OK"},
               400: {"model": ErrorResponseData, "description": "Api excel upload error"}
           })
@inject
async def upload_from_excel(response: Response,
                            supplier_id: str = Path(..., description="Код поставщика"),
                            wares_group: str = Path(..., description="Товарная группа"),
                            application_id: str = Query(None, description="Идентификатор заявки",
                                                        alias="applicationId"),
                            body: PriceChangeApplicationData = Body(...),
                            # data: str = Query(None, description="Файл эксель", alias="data"),
                            service: PriceChangeService = Depends(
                                Provide[PriceChangeContainer.price_change_service])):
    """
    Загрузить информацию о ценах из excel
    """
    try:
        data = await service.get_wares_from_excel(supplier_id, wares_group, application_id, body)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return WaresListExcelSuccessResponseData(data=data)


@v1_0.get("/application/excel/{application_id}", responses={
    200: {"model": ExcelSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_excel_application(application_id: str = Path(..., description="Идентификатор заявки"),
                                service: PriceChangeService = Depends(
                                    Provide[PriceChangeContainer.price_change_service])):
    """
    Получает отчет по заявке excel
    """
    try:
        data = await service.get_excel_application(application_id)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return ExcelSuccessResponseData(data=data)


@v1_0.post("/application/re_approve", responses={
    200: {"model": ApplicationsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_application_re_approve(body: PriceChangeApplicationReApproveData = Body(...),
                                     supplier_id: str = Query(None, description="Поставщик",
                                                              alias="supplierId"),
                                     service: PriceChangeService = Depends(
                                         Provide[PriceChangeContainer.price_change_service])):
    """
    Отправляет заявку на пересогласование
    """
    try:
        application_id = await service.application_re_approve(body)
        data = await service.get_applications(supplier_id, application_id)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationsSuccessResponseData(data=data)


@v1_0.post("/application/send_to_approve", responses={
    200: {"model": ApplicationsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_application_send_to_approve(body: PriceChangeApplicationSendToApproveData = Body(...),
                                          service: PriceChangeService = Depends(
                                              Provide[PriceChangeContainer.price_change_service])):
    """
    Отправляет заявку на согласование
    """
    try:
        application_id = await service.application_send_to_approve(body)
        data = await service.get_applications(body.data.supplier_code, application_id)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationsSuccessResponseData(data=data)


@v1_0.post("/application/cancel_formation", responses={
    200: {"model": ApplicationsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_application_cancel_formation(body: PriceChangeApplicationReApproveData = Body(...),
                                           supplier_id: str = Query(None, description="Поставщик",
                                                                    alias="supplierId"),
                                           service: PriceChangeService = Depends(
                                               Provide[PriceChangeContainer.price_change_service])):
    """
    Отменяет формирование заявки
    """
    try:
        application_id = await service.application_cancel_formation(body)
        data = await service.get_applications(supplier_id, application_id)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationsSuccessResponseData(data=data)


@v1_0.get("/application/attachments/{application_id}", responses={
    200: {"model": ApplicationAttachmentsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_application_attachments(application_id: str = Path(..., description="Идентификатор заявки"),
                                      service: PriceChangeService = Depends(
                                          Provide[PriceChangeContainer.price_change_service])):
    """
    Получает список файлов, прикрепленных к заявке
    """
    try:
        data = await service.get_application_attachments(application_id)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationAttachmentsSuccessResponseData(data=data)


@v1_0.post("/application/attachments/{application_id}", responses={
    200: {"model": ApplicationAttachmentsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def post_application_attachment(application_id: str = Path(..., description="Идентификатор заявки"),
                                      body: PriceChangeApplicationAttachmentsAdd = Body(...),
                                      service: PriceChangeService = Depends(
                                          Provide[PriceChangeContainer.price_change_service])):
    """
    Прикрепляет файл к заявке
    """
    try:
        file = await service.post_application_attachment(application_id, body)
        data = await service.get_application_attachments(application_id, file)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationAttachmentsSuccessResponseData(data=data)


@v1_0.delete("/application/attachments/{application_id}", responses={
    200: {"model": IdSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def del_application_attachment(application_id: str = Path(..., description="Идентификатор заявки"),
                                     body: IDBody = Body(...),
                                     service: PriceChangeService = Depends(
                                         Provide[PriceChangeContainer.price_change_service])):
    """
    Удаляет файл
    """
    try:
        await service.del_application_attachment(application_id, body)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return IdSuccessResponseData(data={"id": body.id})


@v1_0.get("/wares/rules", responses={
    200: {"model": WaresRulesSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_wares_rules(service: PriceChangeService = Depends(
    Provide[PriceChangeContainer.price_change_service])):
    """
    Получает список правил при изменении цен у номенклатуре
    """
    try:
        data = await service.get_wares_rules()
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return WaresRulesSuccessResponseData(data=data)


@v1_0.get("/applications/statistics/supplier/{supplier_id}",
          responses={
              200: {"model": PriceApplicationsStatisticsSuccessResponseData,
                    "description": "Success api schedule delivery applications"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
          })
@inject
async def api_price_applications_statistics(supplier_id: str = Path(..., description="Код поставщика"),
                                            service: PriceChangeService = Depends(
                                                Provide[PriceChangeContainer.price_change_service])):
    """
    Получает информацию по заявкам для виджета
    """
    try:
        data = await service.get_applications_statistics(supplier_id)
    except PriceChangeException as e:
        return ErrorResponseData(messages=e.args)

    return PriceApplicationsStatisticsSuccessResponseData(data=data)
