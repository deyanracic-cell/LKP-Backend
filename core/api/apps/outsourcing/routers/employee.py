from typing import Optional

from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Depends
from fastapi.params import Body, Path, Param
from setuptools.command.alias import alias

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.containers import OutsourcingContainer
from core.api.apps.outsourcing.exceptions import OutsourcingException, OutsourcingManyPassportException, \
    OutsourcingErrorCheckBNSException
from core.api.apps.outsourcing.schemas.body import OutsourcingEmployee, OutsourcingAddExcelEmployeeBody
from core.api.apps.outsourcing.schemas.responses import EmployeesSuccessResponseData, StatusEmployeeSuccessResponseData
from core.api.apps.outsourcing.services.v1.services import OutsourcingEmployeeService, OutsourcingUnreliableService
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
                        employee_guid: Optional[str] = Param(None, alias="employeeGuid", description="Идентификаторы сотрудников через ','"),
                        return_files: Optional[bool] = Param(False, alias="returnFiles", description="Признак, возвращать ли фото"),
                        service: OutsourcingEmployeeService = Depends(
                            Provide[OutsourcingContainer.employee_service])):
    """
    Получает сотрудников аутсорсеров
    """
    try:
        data = await service.get_employees(supplier_id=supplier_id, stores=stores, employee_guid=employee_guid, return_files=return_files)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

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


@v1_0.patch("/employees/{employee_guid}",
            responses={
                200: {"model": EmployeesSuccessResponseData,
                      "description": "Ok"},
                400: {"model": ErrorResponseData, "description": "Api error"}
            })
@inject
async def api_update_employee(employee_guid: str = Path(..., description="ГУИД сотрудника"),
                              user: User = Depends(get_user),
                              body: OutsourcingEmployee = Body(...),

                              service: OutsourcingEmployeeService = Depends(
                                  Provide[OutsourcingContainer.employee_service])):
    """
    Обновляет настройки пользователя
    """
    try:
        data = await service.update_employee(employee_guid, body, user)
    except OutsourcingException as e:
        return ErrorResponseData(messages=e.args)

    return EmployeesSuccessResponseData(data=data)
