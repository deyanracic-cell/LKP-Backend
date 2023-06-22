from typing import Optional

from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Depends
from fastapi.params import Query, Body

from core.api.apps.outsourcing.containers import OutsourcingContainer
from core.api.apps.outsourcing.exceptions import OutsourcingException
from core.api.apps.outsourcing.schemas.body import OutsourcingAddEmployeeBody, OutsourcingAddExcelEmployeeBody, \
    OutsourcingAddPretensionBody, OutsourcingAttachmentsAdd
from core.api.apps.outsourcing.schemas.responses import ApplicationsSuccessResponseData, EmployeesSuccessResponseData, \
    PretensionsSuccessResponseData, EmployeesWorkTimeSuccessResponseData, IdSuccessResponseData, \
    ApplicationAttachmentsSuccessResponseData
from core.api.apps.outsourcing.service_vTEST import OutsourcingServiceTEST
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData

v1_0 = APIRouter()


@v1_0.get("/applications/{supplier_id}/{date_from}/{date_to}/{stores}", responses={
    200: {"model": ApplicationsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_applications(supplier_id: str = Query(None, description="Код поставщика"),
                           date_from: Optional[str] = Query(None, description="Период с..."),
                           date_to: Optional[str] = Query(None, description="Период по..."),
                           stores: Optional[str] = Query(None, description="Список магазинов"),
                           service: OutsourcingServiceTEST = Depends(
                               Provide[OutsourcingContainer.outsourcing_service_test])):
    """
    Получает заявки на аутсорс
    """
    try:
        data = await service.get_applications(supplier_id, date_from, date_to, stores)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationsSuccessResponseData(data=data)


@v1_0.get("/employees/{supplier_id}/{stores}", responses={
    200: {"model": EmployeesSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_employees(supplier_id: str = Query(None, description="Код поставщика"),
                        stores: Optional[str] = Query(None, description="Список магазинов"),
                        service: OutsourcingServiceTEST = Depends(
                            Provide[OutsourcingContainer.outsourcing_service_test])):
    """
    Получает сотрудников аутсорсеров
    """
    try:
        data = await service.get_employees(supplier_id=supplier_id, stores=stores)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return EmployeesSuccessResponseData(data=data)


@v1_0.post("/employees/{supplier_id}",
           responses={
               200: {"model": EmployeesSuccessResponseData,
                     "description": "Ok"},
               400: {"model": ErrorResponseData, "description": "Api error"}
           })
@inject
async def api_add_employee(supplier_id: str = Query(None, description="Код поставщика"),
                           body: OutsourcingAddEmployeeBody = Body(...),
                           service: OutsourcingServiceTEST = Depends(
                               Provide[OutsourcingContainer.outsourcing_service_test])):
    """
    Сохраняет настройки пользователя
    """
    try:
        data = await service.add_employee(supplier_id, body)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)
    return EmployeesSuccessResponseData(data=data)


@v1_0.post("/employees/excel/{supplier_id}",
           responses={
               200: {"model": EmployeesSuccessResponseData,
                     "description": "Ok"},
               400: {"model": ErrorResponseData, "description": "Api error"}
           })
@inject
async def api_add_excel_employee(supplier_id: str = Query(None, description="Код поставщика"),
                                 body: OutsourcingAddExcelEmployeeBody = Body(...),
                                 service: OutsourcingServiceTEST = Depends(
                                     Provide[OutsourcingContainer.outsourcing_service_test])):
    """
    Прикрепляет файл к заявке
    """
    try:
        file = await service.add_employee_excel(supplier_id, body)
        data = await service.get_employees(supplier_id=supplier_id, employee_guid=(','.join(file)))
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)
    return EmployeesSuccessResponseData(data=data)


@v1_0.delete("/employees/{supplier_id}/{employee_guid}",
             responses={
                 200: {"model": SuccessResponseData,
                       "description": "Ok"},
                 400: {"model": ErrorResponseData, "description": "Api error"}
             })
@inject
async def api_delete_employee(supplier_id: str = Query(None, description="Код поставщика"),
                              employee_guid: str = Query(None, description="ГУИД сотрудника"),
                              service: OutsourcingServiceTEST = Depends(
                                  Provide[OutsourcingContainer.outsourcing_service_test])):
    """
    Декативирует сотрудника
    """
    try:
        file = await service.delete_employee(supplier_id, employee_guid)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)
    return SuccessResponseData()


@v1_0.get("/pretensions/{supplier_id}/{date_from}/{date_to}/{stores}", responses={
    200: {"model": PretensionsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_pretensions(supplier_id: str = Query(None, description="Код поставщика"),
                          date_from: Optional[str] = Query(None, description="Период с..."),
                          date_to: Optional[str] = Query(None, description="Период по..."),
                          stores: Optional[str] = Query(None, description="Список магазинов"),
                          service: OutsourcingServiceTEST = Depends(
                              Provide[OutsourcingContainer.outsourcing_service_test])):
    """
    Получает сотрудников аутсорсеров
    """
    try:
        data = await service.get_pretensions(supplier_id=supplier_id, stores=stores, date_from=date_from,
                                             date_to=date_to)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return PretensionsSuccessResponseData(data=data)


@v1_0.post("/pretensions/{supplier_id}", responses={
    200: {"model": PretensionsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_pretensions(supplier_id: str = Query(None, description="Код поставщика"),
                          body: OutsourcingAddPretensionBody = Body(...),
                          service: OutsourcingServiceTEST = Depends(
                              Provide[OutsourcingContainer.outsourcing_service_test])):
    """
    СОхраняет претензию
    """
    try:
        pretension = await service.add_pretension(supplier_id, body)
        data = await service.get_pretensions(supplier_id=supplier_id, pretension_guid=pretension)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return PretensionsSuccessResponseData(data=data)


@v1_0.get("/employees/work_time/{supplier_id}/{date_from}/{date_to}/{store}", responses={
    200: {"model": EmployeesWorkTimeSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_employees_work_time(supplier_id: str = Query(None, description="Код поставщика"),
                                  date_from: Optional[str] = Query(None, description="Период с..."),
                                  date_to: Optional[str] = Query(None, description="Период по..."),
                                  store: Optional[str] = Query(None, description="Магазин"),
                                  service: OutsourcingServiceTEST = Depends(
                                      Provide[OutsourcingContainer.outsourcing_service_test])):
    """
    Получает сотрудников и вид работ по направлению за указанный период на магазине
    """
    try:
        data = await service.get_employees_work_time(supplier_id=supplier_id, store=store, date_from=date_from,
                                                     date_to=date_to)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return EmployeesWorkTimeSuccessResponseData(data=data)


@v1_0.get("/pretension/{application_id}/attachments", responses={
    200: {"model": ApplicationAttachmentsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_application_attachments(application_id: str = Query(None, description="Идентификатор заявки"),
                                      service: OutsourcingServiceTEST = Depends(
                                          Provide[OutsourcingContainer.outsourcing_service_test])):
    """
    Получает список файлов, прикрепленных к заявке
    """
    try:
        data = await service.get_pretension_attachments(application_id)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationAttachmentsSuccessResponseData(data=data)


@v1_0.post("/pretension/{application_id}/attachments", responses={
    200: {"model": ApplicationAttachmentsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def post_application_attachment(application_id: str = Query(None, description="Идентификатор заявки"),
                                      body: OutsourcingAttachmentsAdd = Body(...),
                                      service: OutsourcingServiceTEST = Depends(
                                          Provide[OutsourcingContainer.outsourcing_service_test])):
    """
    Прикрепляет файл к заявке
    """
    try:
        file = await service.post_pretension_attachment(application_id, body)
        data = await service.get_pretension_attachments(application_id, file)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationAttachmentsSuccessResponseData(data=data)


@v1_0.delete("/pretension/{application_id}/attachments/{attachment_id}", responses={
    200: {"model": IdSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def del_application_attachment(application_id: str = Query(None, description="Идентификатор заявки"),
                                     attachment_id: str = Query(None, description="Идентификатор заявки"),
                                     service: OutsourcingServiceTEST = Depends(
                                         Provide[OutsourcingContainer.outsourcing_service_test])):
    """
    Удаляет файл
    """
    try:
        await service.del_pretension_attachment(application_id, attachment_id)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return IdSuccessResponseData(data={"id": attachment_id})
