from typing import Optional

from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Depends
from fastapi.params import Body, Path, Param

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.containers import OutsourcingContainer
from core.api.apps.outsourcing.exceptions import OutsourcingException, OutsourcingManyPassportException, \
    OutsourcingErrorCheckBNSException
from core.api.apps.outsourcing.schemas.body import OutsourcingEmployee, OutsourcingAddExcelEmployeeBody, \
    OutsourcingAddPretensionBody, OutsourcingAttachmentsAdd, OutsourcingApplicationAddRowBody, \
    OutsourcingApplicationAddDayBody
from core.api.apps.outsourcing.schemas.responses import ApplicationsSuccessResponseData, EmployeesSuccessResponseData, \
    PretensionsSuccessResponseData, EmployeesWorkTimeSuccessResponseData, IdSuccessResponseData, \
    ApplicationAttachmentsSuccessResponseData, OutsourcingPretensionInfoSuccessResponseData, \
    GetOutsourcingStatisticSuccessResponseData, OutsourcingApplicationDayEmployeesResponseData, \
    StatusEmployeeSuccessResponseData
from core.api.apps.outsourcing.services.v1.services import OutsourcingService, OutsourcingEmployeeService, \
    OutsourcingUnreliableService, OutsourcingPretensionService
from core.base.schemas.responses import ErrorResponseData, SuccessResponseData
from core.srv.dependencies import get_user
from core.srv.services.excel.exceptions import UploadExcelException

v1_0 = APIRouter()
v1_0_no_protection = APIRouter()


@v1_0_no_protection.post("/employee/upload", responses={
    200: {"model": SuccessResponseData,
          "description": "Ok"}
})
@inject
async def api_upload_photo():
    """
    Загрузка фото сотрудника
    """
    return SuccessResponseData(data={'OK'})


@v1_0.get("/statistic/{supplier_id}", responses={
    200: {"model": GetOutsourcingStatisticSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api invoices applications error"},
})
@inject
async def api_get_outsourcing_statistic(supplier_id: str = Path(..., description="Код поставщика"),
                                        service: OutsourcingService = Depends(
                                            Provide[OutsourcingContainer.outsourcing_service])):
    """
    Получает статистику для виджета на главном экране
    """
    try:
        data = await service.get_outsourcing_statistic(supplier_id)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return GetOutsourcingStatisticSuccessResponseData(data=data)


@v1_0.get("/applications/{supplier_id}/{date_from}/{date_to}/{stores}", responses={
    200: {"model": ApplicationsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_applications(supplier_id: str = Path(..., description="Код поставщика"),
                           date_from: Optional[str] = Path(..., description="Период с..."),
                           date_to: Optional[str] = Path(..., description="Период по..."),
                           stores: Optional[str] = Path(..., description="Список магазинов"),

                           service: OutsourcingService = Depends(
                               Provide[OutsourcingContainer.outsourcing_service])):
    """
    Получает заявки на аутсорс
    """
    try:
        data = await service.get_applications(supplier_id, date_from, date_to, stores)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return ApplicationsSuccessResponseData(data=data)


@v1_0.get("/application/employees/{supplier_id}/{date}/{store}/{direction}/{type_work}/{guid_task}", responses={
    200: {"model": OutsourcingApplicationDayEmployeesResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_application_day_employees(supplier_id: str = Path(..., description="Код поставщика"),
                                        date: Optional[str] = Path(..., description="Дата"),
                                        store: Optional[str] = Path(..., description="Магазин"),
                                        direction: Optional[str] = Path(..., description="Направление"),
                                        type_work: Optional[str] = Path(..., description="Вид работы"),
                                        guid_task: Optional[str] = Path(..., description="Идентификатор заявки"),

                                        service: OutsourcingService = Depends(
                                            Provide[OutsourcingContainer.outsourcing_service])):
    """
    Получает сотрудников заявки Планирование дня на аутсорс
    """
    try:
        data = await service.get_application_day_employees(supplier_id, date, store, type_work, direction, guid_task)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return OutsourcingApplicationDayEmployeesResponseData(data=data)


@v1_0.post("/applications/{supplier_id}/{date_from}/{date_to}", responses={
    200: {"model": ApplicationsSuccessResponseData,
          "description": "Ok"},
    400: {"model": ErrorResponseData, "description": "Api error"}
})
@inject
async def api_add_application_row(supplier_id: str = Path(..., description="Код поставщика"),
                                  date_from: Optional[str] = Path(..., description="Период с..."),
                                  date_to: Optional[str] = Path(..., description="Период по..."),
                                  body: OutsourcingApplicationAddRowBody = Body(...),
                                  user: User = Depends(get_user),

                                  service: OutsourcingService = Depends(
                                      Provide[OutsourcingContainer.outsourcing_service])):
    """
    Назначает сотрудников по строке
    """
    try:
        await service.add_application_row(supplier_id, body, user)
        data = await service.get_applications(supplier_id, date_from, date_to, body.store, body.type_work,
                                              body.direction, body.guid_string_task)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)
    return ApplicationsSuccessResponseData(data=data)


@v1_0.post("/applications/day/{supplier_id}/{date_from}/{date_to}", responses={
    200: {"model": ApplicationsSuccessResponseData,
          "description": "Ok"},
    400: {"model": ErrorResponseData, "description": "Api error"}
})
@inject
async def api_add_application_day(supplier_id: str = Path(..., description="Код поставщика"),
                                  date_from: Optional[str] = Path(..., description="Период с..."),
                                  date_to: Optional[str] = Path(..., description="Период по..."),
                                  body: OutsourcingApplicationAddDayBody = Body(...),
                                  user: User = Depends(get_user),

                                  service: OutsourcingService = Depends(
                                      Provide[OutsourcingContainer.outsourcing_service])):
    """
    Планирование сотрудников на день
    """
    try:
        await service.add_application_day(supplier_id, body, user)
        data = await service.get_applications(supplier_id, date_from, date_to, body.store, body.type_work,
                                              body.direction, body.guid_string_task)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)
    return ApplicationsSuccessResponseData(data=data)


@v1_0.get("/applications/{supplier_id}/employees/{guid}/unreliable/status", responses={
    200: {"model": StatusEmployeeSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def get_status_unreliable_employee(supplier_id: str = Path(..., description="Код поставщика"),
                                         guid: str = Path(..., description="GUID сотрудника"),

                                         service: OutsourcingEmployeeService = Depends(
                                             Provide[OutsourcingContainer.employee_service])):
    """
    Получает статус сотрудника в базе неблагонадежных сотрудников по GUID в 1С
    """
    try:
        data = await service.employee_unreliable_status(supplier_id=supplier_id, employee_guid=guid)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return StatusEmployeeSuccessResponseData(data=data)


@v1_0.post("/employees/unreliable/check", responses={
    200: {"model": StatusEmployeeSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def run_check_unreliable(user: User = Depends(get_user),
                               body: OutsourcingEmployee = Body(...),

                               service: OutsourcingUnreliableService = Depends(
                                   Provide[OutsourcingContainer.unreliable_service])):
    """
    Запускает проверку сотрудника в базе неблагонадежных сотрудников
    """
    try:
        data = await service.run_check_unreliable(user, body)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return StatusEmployeeSuccessResponseData(data=data)


@v1_0.get("/employees", responses={
    200: {"model": EmployeesSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_employees(supplier_id: str = Param(..., alias='supplierId', description="Код поставщика"),
                        stores: Optional[str] = Param(None, description="Список магазинов"),

                        service: OutsourcingEmployeeService = Depends(
                            Provide[OutsourcingContainer.employee_service])):
    """
    Получает сотрудников аутсорсеров
    """
    try:
        data = await service.get_employees(supplier_id=supplier_id, stores=stores)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    for employee in data:
        employee.file_data = None  # пока нет необходимости отправлять фото
    return EmployeesSuccessResponseData(data=data)


@v1_0.post("/employees",
           responses={
               200: {"model": EmployeesSuccessResponseData,
                     "description": "Ok"},
               400: {"model": ErrorResponseData, "description": "Api error"}
           })
@inject
async def api_add_employee(supplier_id: str = Param(..., alias='supplierId', description="Код поставщика"),
                           user: User = Depends(get_user),
                           body: OutsourcingEmployee = Body(...),

                           service: OutsourcingEmployeeService = Depends(
                               Provide[OutsourcingContainer.employee_service])):
    """
    Сохраняет настройки пользователя
    """
    try:
        data = await service.add_employee(supplier_id, body, user)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    for employee in data:
        employee['fileData'] = None  # пока нет необходимости отправлять фото
    return EmployeesSuccessResponseData(data=data)


@v1_0.post("/employees/excel/upload/{supplier_id}",
           responses={
               200: {"model": EmployeesSuccessResponseData,
                     "description": "Ok"},
               400: {"model": ErrorResponseData, "description": "Api error"}
           })
@inject
async def api_add_excel_employee(supplier_id: str = Path(..., description="Код поставщика"),
                                 body: OutsourcingAddExcelEmployeeBody = Body(...),
                                 user: User = Depends(get_user),

                                 service: OutsourcingEmployeeService = Depends(
                                     Provide[OutsourcingContainer.employee_service])):
    """
    Прикрепляет файл к заявке
    """
    try:
        data = await service.add_employees_excel(supplier_id, body.data, user)
    except UploadExcelException:
        return ErrorResponseData(messages=['Неверный формат файла'])
    except OutsourcingManyPassportException as e:
        return ErrorResponseData(messages=[f'В файле несколько строк с одним паспортом: {e.args[0]}'])
    except OutsourcingErrorCheckBNSException as e:
        return ErrorResponseData(messages=[e.args[0]])
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    for employee in data:
        employee['fileData'] = None  # пока нет необходимости отправлять фото
    return EmployeesSuccessResponseData(data=data)


@v1_0.delete("/employees/{employee_guid}",
             responses={
                 200: {"model": SuccessResponseData,
                       "description": "Ok"},
                 400: {"model": ErrorResponseData, "description": "Api error"}
             })
@inject
async def api_delete_employee(supplier_id: str = Param(..., description="Код поставщика", alias='supplierId'),
                              employee_guid: str = Path(..., description="ГУИД сотрудника"),
                              user: User = Depends(get_user),

                              service: OutsourcingEmployeeService = Depends(
                                  Provide[OutsourcingContainer.employee_service])):
    """
    Декативирует сотрудника
    """
    try:
        await service.delete_employee(supplier_id, employee_guid, user)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)
    return SuccessResponseData()


@v1_0.get("/pretensions/{supplier_id}/{date_from}/{date_to}/{stores}", responses={
    200: {"model": PretensionsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_pretensions(supplier_id: str = Path(..., description="Код поставщика"),
                          date_from: Optional[str] = Path(..., description="Период с..."),
                          date_to: Optional[str] = Path(..., description="Период по..."),
                          stores: Optional[str] = Path(..., description="Список магазинов"),

                          service: OutsourcingPretensionService = Depends(
                              Provide[OutsourcingContainer.pretension_service])):
    """
    Получает претензии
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
async def post_pretensions(supplier_id: str = Path(..., description="Код поставщика"),
                           body: OutsourcingAddPretensionBody = Body(...),
                           user: User = Depends(get_user),

                           service: OutsourcingPretensionService = Depends(
                               Provide[OutsourcingContainer.pretension_service])):
    """
    Сохраняет претензию
    """
    try:
        pretension = await service.add_pretension(supplier_id, body, user)
        if body.need_send_to_approve:
            await service.send_to_approve_pretension(pretension, user)
        data = await service.get_pretensions(supplier_id=supplier_id, pretension_guid=pretension)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return PretensionsSuccessResponseData(data=data)


@v1_0.get("/employees/work_time/{supplier_id}/{date_from}/{date_to}/{store}", responses={
    200: {"model": EmployeesWorkTimeSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_employees_work_time(supplier_id: str = Path(..., description="Код поставщика"),
                                  date_from: Optional[str] = Path(..., description="Период с..."),
                                  date_to: Optional[str] = Path(..., description="Период по..."),
                                  store: Optional[str] = Path(..., description="Магазин"),

                                  service: OutsourcingEmployeeService = Depends(
                                      Provide[OutsourcingContainer.employee_service])):
    """
    Получает сотрудников и вид работ по направлению за указанный период на магазине
    """
    try:
        data = await service.get_employees_work_time(supplier_id=supplier_id, store=store, date_from=date_from,
                                                     date_to=date_to)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return EmployeesWorkTimeSuccessResponseData(data=data)


@v1_0.get("/pretension/{pretension_id}", responses={
    200: {"model": OutsourcingPretensionInfoSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_pretension_info(pretension_id: str = Path(..., description="Идентификатор заявки"),
                              service: OutsourcingPretensionService = Depends(
                                  Provide[OutsourcingContainer.pretension_service])):
    """
    Получает полную информацию по претензии
    """
    try:
        data = await service.get_pretension_info(pretension_id)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return OutsourcingPretensionInfoSuccessResponseData(data=data)


@v1_0.get("/pretension/{application_id}/attachments", responses={
    200: {"model": ApplicationAttachmentsSuccessResponseData, "description": "OK"},
    400: {"model": ErrorResponseData, "description": "Api error"},
})
@inject
async def api_application_attachments(application_id: str = Path(..., description="Идентификатор заявки"),
                                      service: OutsourcingPretensionService = Depends(
                                          Provide[OutsourcingContainer.pretension_service])):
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
async def post_application_attachment(application_id: str = Path(..., description="Идентификатор заявки"),
                                      body: OutsourcingAttachmentsAdd = Body(...),
                                      service: OutsourcingPretensionService = Depends(
                                          Provide[OutsourcingContainer.pretension_service])):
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
async def del_application_attachment(application_id: str = Path(..., description="Идентификатор заявки"),
                                     attachment_id: str = Path(..., description="Идентификатор заявки"),
                                     user: User = Depends(get_user),
                                     service: OutsourcingPretensionService = Depends(
                                         Provide[OutsourcingContainer.pretension_service])):
    """
    Удаляет файл
    """
    try:
        await service.del_pretension_attachment(application_id, attachment_id, user)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return IdSuccessResponseData(data={"id": attachment_id})
