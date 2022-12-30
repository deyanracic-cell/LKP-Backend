from typing import Optional
from fastapi import APIRouter, Response, Depends, status
from fastapi.params import Security, Query, Body
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.api.apps.scheduledelivery.models import Settings
from core.api.apps.scheduledelivery.containers import ScheduleDeliveryContainer
from core.api.apps.scheduledelivery.exceptions import ScheduleDeliveryException
from core.api.apps.scheduledelivery.schemas.body import ScheduleDeliveryApplicationBody, \
    ScheduleDeliverySendApplicationBody, ScheduleDeliveryChgApprovalApplicationBody, ScheduleDeliverySettingsEditBody, \
    ScheduleDeliveryConditionsDeleteBody
from core.api.apps.scheduledelivery.schemas.responces import ScheduleDeliverySuccessResponseData, \
    ExcelSuccessResponseData, ScheduleDeliveryCondSuccessResponseData, ScheduleDeliveryApplicationsSuccessResponseData, \
    ScheduleDeliveryApplicationConditionSuccessResponseData, ScheduleDeliveryApplicationStatusSuccessResponseData, \
    ScheduleDeliveryApplicationFromSuccessResponseData, ScheduleDeliveryApplicationsStatisticsSuccessResponseData, \
    ScheduleDeliveryAvailableSendingSuccessResponseData, ScheduleDeliverySettingsSuccessResponseData, \
    ChangeApplicationSuccessResponseData, ScheduleDeliveryPossibleOptionsSuccessResponseData, \
    ScheduleDeliveryPeriodSuccessResponseData
from core.api.apps.scheduledelivery.service_v1 import ScheduleService, ConditionService, ApplicationService, \
    CommonService
from core.srv.db.mongodb import engine
from core.srv.messages_log import MessagesLog
from core.srv.services.security.security import api_key_header
from starlette.exceptions import HTTPException
from dependency_injector.wiring import inject, Provide

v1_0 = APIRouter()


@v1_0.get("/comm/{supplier_id}/{date_from}/{date_to}/{stores}", responses={
    200: {"model": ScheduleDeliverySuccessResponseData, "description": "Success api schedule delivery"},
    400: {"model": ErrorResponseData, "description": "Api schedule delivery error"}
})
@inject
async def api_schedule_delivery(response: Response,
                                authorization: str = Security(api_key_header),
                                supplier_id: str = Query(None, description="Код поставщика"),
                                date_from: Optional[str] = Query(None, description="Период с..."),
                                date_to: Optional[str] = Query(None, description="Период по..."),
                                stores: Optional[str] = Query(None, description="Список магазинов"),
                                service: ScheduleService = Depends(
                                    Provide[ScheduleDeliveryContainer.schedule_service])):
    """
    Получает график доставки поставщика
    """
    try:
        data = await service.get_schedule_delivery(supplier_id, date_from, date_to, stores)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliverySuccessResponseData(data=data)


@v1_0.get("/excel/comm/{supplier_id}/{date_from}/{date_to}/{stores}",
          responses={
              200: {"model": ExcelSuccessResponseData, "description": "Success api schedule delivery"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery error"}
          })
@inject
async def excel_schedule_delivery(response: Response,
                                  authorization: str = Security(api_key_header),
                                  supplier_id: str = Query(None, description="Код поставщика"),
                                  date_from: Optional[str] = Query(None, description="Период с..."),
                                  date_to: Optional[str] = Query(None, description="Период по..."),
                                  stores: Optional[str] = Query(None, description="Список магазинов"),
                                  service: ScheduleService = Depends(
                                      Provide[ScheduleDeliveryContainer.schedule_service])):
    """
    Получает отчет excel график доставки поставщика
    """
    try:
        data = await service.get_excel_schedule_delivery(supplier_id, date_from, date_to, stores)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ExcelSuccessResponseData(data=data)


@v1_0.get("/conditions/{login}/{supplier_id}/{stores}/{temporary_or_regular}",
          responses={
              200: {"model": ScheduleDeliveryCondSuccessResponseData, "description": "Success api schedule delivery "
                                                                                     "conditions"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery conditions error"}
          })
@inject
async def api_schedule_delivery_conditions(response: Response,
                                           authorization: str = Security(api_key_header),
                                           login: str = Query(None, description="Код поставщика"),
                                           supplier_id: str = Query(None, description="Код поставщика"),
                                           stores: Optional[str] = Query(None, description="Список магазинов"),
                                           temporary_or_regular: Optional[str] = Query(None, description="Постоянные, "
                                                                                                         "временные "
                                                                                                         "условия"),
                                           service: ConditionService = Depends(
                                               Provide[ScheduleDeliveryContainer.condition_service])):
    """
    Получает условия графика доставки поставщика
    """
    try:
        settings = await engine.find_one(Settings, Settings.login == login)
        data = await service.get_schedule_delivery_conditions(supplier_id, stores,
                                                              'True' if settings and settings.crash_by_region else 'False',
                                                              'True' if settings and settings.crash_by_city else 'False',
                                                              temporary_or_regular)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryCondSuccessResponseData(data=data)


@v1_0.get("/excel/conditions/{login}/{supplier_id}/{stores}",
          responses={
              200: {"model": ExcelSuccessResponseData, "description": "Success api schedule delivery conditions"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery conditions error"}
          })
@inject
async def excel_schedule_delivery_conditions(response: Response,
                                             authorization: str = Security(api_key_header),
                                             login: str = Query(None, description="Код поставщика"),
                                             supplier_id: str = Query(None, description="Код поставщика"),
                                             stores: Optional[str] = Query(None, description="Список магазинов"),
                                             service: ConditionService = Depends(
                                                 Provide[ScheduleDeliveryContainer.condition_service])):
    """
    Получает отчет excel условия графика доставки поставщика
    """
    try:
        data = await service.get_excel_schedule_delivery_conditions(supplier_id, stores)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ExcelSuccessResponseData(data=data)


@v1_0.post("/applications/conditions/delete",
           responses={
               200: {"model": ChangeApplicationSuccessResponseData, "description": "Success api schedule delivery "
                                                                                   "conditions del"},
               400: {"model": ErrorResponseData, "description": "Api schedule delivery conditions del error"}
           })
@inject
async def api_delete_condition(response: Response,
                               authorization: str = Security(api_key_header),
                               body: ScheduleDeliveryConditionsDeleteBody = Body(...),
                               service: ApplicationService = Depends(
                                   Provide[ScheduleDeliveryContainer.application_service])):
    """
    Создает завяку на удаление графика
    """
    try:
        data = await service.application_conditions_delete(body)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ChangeApplicationSuccessResponseData(data={'id': data})


@v1_0.get("/applications/{supplier_id}/{user_uuid}/{date_from}/{date_to}/{stores}/{status}/{authors}",
          responses={
              200: {"model": ScheduleDeliveryApplicationsSuccessResponseData,
                    "description": "Success api schedule delivery applications"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
          })
@inject
async def api_schedule_delivery_applications(response: Response,
                                             authorization: str = Security(api_key_header),
                                             supplier_id: str = Query(None, description="Код поставщика"),
                                             user_uuid: str = Query(None, description="Пользователь"),
                                             date_from: Optional[str] = Query(None,
                                                                              description="Период с..."),
                                             date_to: Optional[str] = Query(None, description="Период по..."),
                                             stores: Optional[str] = Query(None, description="Список магазинов"),
                                             status: Optional[str] = Query(None, description="Статусы"),
                                             authors: Optional[str] = Query(None, description="Создатели"),
                                             service: ApplicationService = Depends(
                                                 Provide[ScheduleDeliveryContainer.application_service])):
    """
    Получает заявки на изменения условий графика доставки поставщика
    """
    try:
        data = await service.get_schedule_delivery_applications(supplier_id, user_uuid, None, date_from, date_to,
                                                                stores, status, authors)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryApplicationsSuccessResponseData(data=data)


@v1_0.get("/application_info/{supplier_id}/{user_uuid}/{sd_application_id}",
          responses={
              200: {"model": ScheduleDeliveryApplicationsSuccessResponseData,
                    "description": "Success api schedule delivery application"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery application error"}
          })
@inject
async def api_schedule_delivery_application_info(response: Response,
                                                 authorization: str = Security(api_key_header),
                                                 supplier_id: str = Query(None, description="Код поставщика"),
                                                 user_uuid: str = Query(None, description="Пользователь"),
                                                 sd_application_id: Optional[str] = Query(None,
                                                                                          description="Идентификатор заявки"),
                                                 service: ApplicationService = Depends(
                                                     Provide[ScheduleDeliveryContainer.application_service])):
    """
    Получает заявки на изменения условий графика доставки поставщика
    """
    try:
        data = await service.get_schedule_delivery_applications(supplier_id, user_uuid, sd_application_id)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryApplicationsSuccessResponseData(data=data)


@v1_0.get("/application/{application_id}",
          responses={
              200: {"model": ScheduleDeliveryApplicationConditionSuccessResponseData,
                    "description": "Success api schedule delivery application"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery application error"}
          })
@inject
async def api_schedule_delivery_application_condition(response: Response,
                                                      authorization: str = Security(api_key_header),
                                                      application_id: Optional[str] = Query(None,
                                                                                            description="Идентификатор заявки"),
                                                      service: ApplicationService = Depends(
                                                          Provide[ScheduleDeliveryContainer.application_service])):
    """
    Получает текущие и новые данные условий поставок по заявке
    """
    try:
        data = await service.get_schedule_delivery_application_condition(application_id)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryApplicationConditionSuccessResponseData(data=data)


@v1_0.get("/application_status",
          responses={
              200: {"model": ScheduleDeliveryApplicationStatusSuccessResponseData,
                    "description": "Success api schedule delivery applications"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
          })
@inject
async def api_schedule_delivery_applications_status(response: Response,
                                                    authorization: str = Security(api_key_header),
                                                    service: ApplicationService = Depends(
                                                        Provide[ScheduleDeliveryContainer.application_service])):
    """
        Получает статусы заявок на изменения условий графика доставки поставщика
    """
    try:
        data = await service.get_applications_status()
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryApplicationStatusSuccessResponseData(data=data)


@v1_0.get("/application_from/{supplier_id}",
          responses={
              200: {"model": ScheduleDeliveryApplicationFromSuccessResponseData,
                    "description": "Success api schedule delivery applications"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
          })
@inject
async def api_schedule_delivery_applications_from(response: Response,
                                                  authorization: str = Security(api_key_header),
                                                  supplier_id: str = Query(None, description="Код поставщика"),
                                                  service: ApplicationService = Depends(
                                                      Provide[ScheduleDeliveryContainer.application_service])):
    """
    Получает список постановщиков заявок на изменения условий графика доставки поставщика
    """
    try:
        data = await service.get_applications_from(supplier_id)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryApplicationFromSuccessResponseData(data=data)


@v1_0.get("/applications/statistics/supplier/{supplier_id}",
          responses={
              200: {"model": ScheduleDeliveryApplicationsStatisticsSuccessResponseData,
                    "description": "Success api schedule delivery applications"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
          })
@inject
async def api_schedule_delivery_applications_statistics(response: Response,
                                                        authorization: str = Security(api_key_header),
                                                        supplier_id: str = Query(None, description="Код поставщика"),
                                                        service: ApplicationService = Depends(
                                                            Provide[ScheduleDeliveryContainer.application_service])):
    """
    Получает информацию по заявкам для виджета
    """
    try:
        data = await service.get_applications_statistics(supplier_id)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryApplicationsStatisticsSuccessResponseData(data=data)


@v1_0.post("/application_add",
           responses={
               200: {"model": ChangeApplicationSuccessResponseData,
                     "description": "Success api add schedule delivery applications"},
               400: {"model": ErrorResponseData, "description": "Api add schedule delivery applications error"}
           })
@inject
async def api_schedule_delivery_application_add(response: Response,
                                                authorization: str = Security(api_key_header),
                                                body: ScheduleDeliveryApplicationBody = Body(...),
                                                service: ApplicationService = Depends(
                                                    Provide[ScheduleDeliveryContainer.application_service])):
    """
    Сохраняет завявку на изменение графика (Но не отправляет её на согласование !)
    """
    try:
        data = await service.application_add(body)
        if body.need_send:
            await service.application_send(ScheduleDeliverySendApplicationBody(sdApplicationId=data,
                                                                               userUuid=body.user_uuid))
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except ScheduleDeliveryException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return ChangeApplicationSuccessResponseData(data={'id': data})


@v1_0.post("/application_send",
           responses={
               200: {"model": ChangeApplicationSuccessResponseData,
                     "description": "Success api send schedule delivery applications"},
               400: {"model": ErrorResponseData, "description": "Api send schedule delivery applications error"}
           })
@inject
async def api_schedule_delivery_application_send(response: Response,
                                                 authorization: str = Security(api_key_header),
                                                 body: ScheduleDeliverySendApplicationBody = Body(...),
                                                 service: ApplicationService = Depends(
                                                     Provide[ScheduleDeliveryContainer.application_service])):
    """
    Отправляет на согласование завявку на изменение графика
    """
    try:
        data = await service.application_send(body)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except ScheduleDeliveryException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return ChangeApplicationSuccessResponseData(data={'id': body.sd_application_id})


@v1_0.post("/application_change_approval",
           responses={
               200: {"model": ChangeApplicationSuccessResponseData,
                     "description": "Success api change approval schedule application"},
               400: {"model": ErrorResponseData, "description": "Api change approval schedule application error"}
           })
@inject
async def application_change_approval(response: Response,
                                      authorization: str = Security(api_key_header),
                                      body: ScheduleDeliveryChgApprovalApplicationBody = Body(...),
                                      service: ApplicationService = Depends(
                                          Provide[ScheduleDeliveryContainer.application_service])):
    """
   Согласовывает/отклоняет заявку
    """
    messages_log = MessagesLog()
    try:

        messages_log.info(message=f'application_change_approval  Start. body: {body}',
                          definition='application_change_approval')
        data = await service.application_change_approval(body)
    except HTTPException as e:
        response.status_code = e.status_code

        messages_log.error(message=f'application_change_approval  HTTPException: {e.detail}',
                           definition='application_change_approval')
        return ErrorResponseData(messages=[e.detail])
    except ScheduleDeliveryException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST

        messages_log.error(message=f'application_change_approval  ScheduleDeliveryException: {e.args}',
                           definition='application_change_approval')
        return ErrorResponseData(messages=e.args)

    messages_log.info(message=f'application_change_approval  End. result: {data}',
                      definition='application_change_approval')

    return ChangeApplicationSuccessResponseData(data={'id': body.sd_application_id})


@v1_0.delete("/application_delete",
             responses={
                 200: {"model": ChangeApplicationSuccessResponseData,
                       "description": "Success api change approval schedule application"},
                 400: {"model": ErrorResponseData, "description": "Api change approval schedule application error"}
             })
@inject
async def api_schedule_delivery_application_change_approval(response: Response,
                                                            authorization: str = Security(api_key_header),
                                                            body: ScheduleDeliverySendApplicationBody = Body(...),
                                                            service: ApplicationService = Depends(
                                                                Provide[
                                                                    ScheduleDeliveryContainer.application_service])):
    """
    Удаляет заявку
    """
    try:
        await service.application_delete(body)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except ScheduleDeliveryException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return ChangeApplicationSuccessResponseData(data={'id': body.sd_application_id})


@v1_0.get("/available_sending/{supplier_id}",
          responses={
              200: {"model": ScheduleDeliveryAvailableSendingSuccessResponseData,
                    "description": "Success api schedule delivery applications"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery applications error"}
          })
@inject
async def api_schedule_delivery_available_sending(response: Response,
                                                  authorization: str = Security(api_key_header),
                                                  supplier_id: str = Query(None, description="Код поставщика"),
                                                  service: CommonService = Depends(
                                                      Provide[ScheduleDeliveryContainer.common_service])):
    """
    Получает способы отправки
    """
    try:
        data = await service.get_available_sending(supplier_id)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryAvailableSendingSuccessResponseData(data=data)


@v1_0.get("/settings/{login}",
          responses={
              200: {"model": ScheduleDeliverySettingsSuccessResponseData,
                    "description": "Success api schedule delivery settings"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery settings error"}
          })
@inject
async def api_schedule_delivery_settings(response: Response,
                                         authorization: str = Security(api_key_header),
                                         login: str = Query(None, description="Пользователь"),
                                         service: CommonService = Depends(
                                             Provide[ScheduleDeliveryContainer.common_service])):
    """
    Получает настройки пользователя
    """
    try:
        data = await service.get_settings(login)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliverySettingsSuccessResponseData(data=data)


@v1_0.put("/settings/{login}",
          responses={
              200: {"model": SuccessResponseData,
                    "description": "Success api send schedule delivery settings"},
              400: {"model": ErrorResponseData, "description": "Api send schedule delivery settings error"}
          })
@inject
async def api_schedule_delivery_application_change_approval(response: Response,
                                                            authorization: str = Security(api_key_header),
                                                            login: str = Query(None, description="Пользователь"),
                                                            body: ScheduleDeliverySettingsEditBody = Body(...),
                                                            service: CommonService = Depends(
                                                                Provide[ScheduleDeliveryContainer.common_service])):
    """
    Сохраняет настройки пользователя
    """
    try:
        await service.settings_edit(login, body)
    except Exception as e:
        return ErrorResponseData(messages=[f'Ошибка при сохранении настроек пользователя: {e}'])
    return SuccessResponseData()


@v1_0.get("/possible_options/{supplier_id}",
          responses={
              200: {"model": ScheduleDeliveryPossibleOptionsSuccessResponseData,
                    "description": "Success api schedule delivery possible options"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery possible options error"}
          })
@inject
async def api_schedule_delivery_possible_options(response: Response,
                                                 authorization: str = Security(api_key_header),
                                                 supplier_id: str = Query(None, description="Код поставщика"),
                                                 service: CommonService = Depends(
                                                     Provide[ScheduleDeliveryContainer.common_service])):
    """
    Получает  соответствие товарных групп + производителей + ТР
    """
    try:
        data = await service.get_possible_options(supplier_id)
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryPossibleOptionsSuccessResponseData(data=data)


@v1_0.post("/application/preview",
           responses={
               200: {"model": ScheduleDeliveryCondSuccessResponseData,
                     "description": "Success api preview schedule delivery applications"},
               400: {"model": ErrorResponseData, "description": "Api preview schedule delivery applications error"}
           })
@inject
async def api_schedule_delivery_application_preview(response: Response,
                                                    authorization: str = Security(api_key_header),
                                                    body: ScheduleDeliveryApplicationBody = Body(...),
                                                    service: ApplicationService = Depends(
                                                        Provide[ScheduleDeliveryContainer.application_service])):
    """
    Получает предварительный просмотр условий, после сохранения заявки
    """
    try:
        data = await service.application_preview(body)
    except HTTPException as e:
        response.status_code = e.status_code
        return ErrorResponseData(messages=[e.detail])
    except ScheduleDeliveryException as e:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryCondSuccessResponseData(data=data)


@v1_0.get("/temporary_period",
          responses={
              200: {"model": ScheduleDeliveryPeriodSuccessResponseData,
                    "description": "Success api schedule delivery temporary period"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery temporary period error"}
          })
@inject
async def api_schedule_delivery_temporary_period(response: Response,
                                                 authorization: str = Security(api_key_header),
                                                 service: CommonService = Depends(
                                                     Provide[ScheduleDeliveryContainer.common_service])):
    """
    Получает  период для временных графиков
    """
    try:
        data = await service.get_temporary_period()
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryPeriodSuccessResponseData(data=data)


@v1_0.get("/prohibition_period",
          responses={
              200: {"model": ScheduleDeliveryPeriodSuccessResponseData,
                    "description": "Success api schedule delivery prohibition period"},
              400: {"model": ErrorResponseData, "description": "Api schedule delivery prohibition period error"}
          })
@inject
async def api_schedule_delivery_prohibition_period(response: Response,
                                                   authorization: str = Security(api_key_header),
                                                   service: CommonService = Depends(
                                                       Provide[ScheduleDeliveryContainer.common_service])):
    """
    Получает  период запрета для применения регулярных графиков
    """
    try:
        data = await service.get_prohibition_period()
    except ScheduleDeliveryException as e:
        return ErrorResponseData(messages=e.args)

    return ScheduleDeliveryPeriodSuccessResponseData(data=data)
