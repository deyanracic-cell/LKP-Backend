import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from core.api.apps.outsourcing.schemas.data import (
    OutsourcingPlanFactDivergenceReportParams,
    OutsourcingSheetCompletedReportParams,
)


class OutsourcingEmployee(BaseModel):
    inn: str = Field(description="ИНН сотрудника")
    name: str = Field(description="ФИО сотрудника")
    firstname: str = Field(description="Имя")
    surname: str = Field(description="Фамилия")
    patronymic: str = Field(description="Отчество")
    birthdate: str = Field(description="Дата рождения")
    address: str = Field(description="Адрес")
    passport_series: str = Field(description="Серия паспорта", alias="passportSeries")
    passport_number: str = Field(description="Номер паспорта", alias="passportNumber")
    phone: str = Field(description="Номер телефона")
    file_data: Optional[str] = Field("", alias="fileData")
    city: str = Field(description="GUID города")
    date: Optional[str] = Field(datetime.datetime.isoformat(datetime.datetime.now()), description="Дата")
    guid_unreliable: str = Field("", description="ГУИД сотрудника в базе НБС", alias="guidUnreliable")
    check_id: str = Field("", description="Идентификатор проверки в базе НБС", alias="checkID")

    old_surname: str = Field("", description="Предыдущая фамилия", alias="oldSurname")
    passport_issue_date: str = Field(description="Дата выдачи паспорта", alias="passportIssueDate")
    edit_more_columns: bool = Field(
        default=True, description="Флаг для определения нужна ли проверка", alias="editMoreColumns"
    )
    employee_guid: Optional[str] = Field(default="", description="GUID сотрудника", alias="employeeGuid")
    document_type: Optional[str] = Field(default="", description="Вид документа", alias="documentType")

    @staticmethod
    def get_id(*keys: str):
        return ":".join(keys)


class OutsourcingAddExcelEmployeeBody(BaseModel):
    data: str = Field(description="Данные", alias="data")


class OutsourcingAddPretensionEmployee(BaseModel):
    employee: str = Field(description="Сотрудник GUID")
    direction: str = Field(description="Направление GUID")
    type_work: str = Field(description="Вид работы GUID", alias="typeWork")
    hours: int = Field(description="Часы")
    date: str = Field(description="Дата работы")


class OutsourcingAddPretensionBody(BaseModel):
    store: str = Field(description="Магазин")
    date_from: Optional[str] = Field(description="Дата", alias="dateFrom")
    date_to: Optional[str] = Field(description="Дата", alias="dateTo")
    comment: Optional[str] = Field(description="Комментарий")
    pretension_id: Optional[str] = Field(description="Комментарий", alias="pretensionId")
    need_send_to_approve: bool = Field(description="Комментарий", alias="needSendToApprove")
    employees: List[OutsourcingAddPretensionEmployee] = Field(description="Список сотрудников, по которым претензия")


class OutsourcingAttachmentsAdd(BaseModel):
    extension: str = Field(description="Расширение", alias="extension")
    name: str = Field(description="Название документа", alias="name")
    data: str = Field(description="Документ", alias="data")
    user_uuid: str = Field(description="Идентификатор пользователя", alias="userUuid")


class OutsourcingApplicationAddRow(BaseModel):
    employee: str = Field(description="Сотрудник GUID")
    date_from: Optional[str] = Field(description="Дата", alias="dateFrom")
    date_to: Optional[str] = Field(description="Дата", alias="dateTo")
    guid_string_task: Optional[str] = Field(description="идентификатор строки заявки", alias="guidStringTask")
    deleted: bool = Field(description="Признак того, что удаляем данного сотрудника из строки")


class OutsourcingApplicationAddRowBody(BaseModel):
    type_work: str = Field(description="Вид работ", alias="typeWork")
    direction: str = Field(description="Направление")
    store: str = Field(description="Магазин")
    guid_string_task: str = Field(description="идентификатор строки заявки", alias="guidStringTask")
    employees: List[OutsourcingApplicationAddRow] = Field(description="Список сотрудников")


class OutsourcingApplicationAddDay(BaseModel):
    employee: str = Field(description="Сотрудник GUID", alias="employeeGuid")
    time_start: Optional[str] = Field(description="Дата", alias="timeStart")
    time_end: Optional[str] = Field(description="Дата", alias="timeEnd")
    guid_string_task: str = Field(description="идентификатор строки заявки", alias="guidStringTask")


class OutsourcingApplicationAddDayBody(BaseModel):
    type_work: str = Field(description="Вид работ", alias="typeWork")
    direction: str = Field(description="Направление")
    store: str = Field(description="Магазин")
    date: Optional[str] = Field(description="Дата", alias="date")
    guid_string_task: str = Field(description="идентификатор строки заявки", alias="guidStringTask")
    employees: List[OutsourcingApplicationAddDay] = Field(description="Список сотрудников")


class OutsourcingSheetCompletedReportBody(OutsourcingSheetCompletedReportParams):
    supplier_id: str = Field(alias="supplierId")


class OutsourcingPlanFactDivergenceReportBody(OutsourcingPlanFactDivergenceReportParams):
    supplier_id: str = Field(alias="supplierId")


class OutsourcingQualityReportBody(BaseModel):
    date_from: datetime.datetime = Field(description="Начало периода отчета", alias="dateFrom")
    date_to: datetime.datetime = Field(description="Конец периода отчета", alias="dateTo")
    supplier_id: str = Field(description="Идентификатор поставщика", alias="supplierId")
    employees: Optional[List[str]] = Field(
        [], description="Идентификаторы сотрудников, по которым будет происходить отбор", alias="employees"
    )
    stores: Optional[List[str]] = Field(
        [], description="Идентификаторы магазинов, по которым будет происходить отбор", alias="stores"
    )
    type_works: Optional[List[str]] = Field(
        [], description="Идентификаторы видов работ, по которым будет происходить отбор", alias="typeWorks"
    )


class OutsourcingApplicationCompleteBody(BaseModel):
    date_from: str = Field(description="Месяц заявок по которому завершают работу", alias="dateFrom")
    store: str = Field(description="Идентификаторы магазинов, по которым завершают работу", alias="store")
    user_login: str = Field(
        description="Логин пользователя от Контрагента, формата адреса электронной почты.", alias="userLogin"
    )
    date_to: str = Field(description="Месяц заявок по которому завершают работу", alias="dateTo")


class OutsourcingApplicationsPagination(BaseModel):
    """Схема пагинации для заявок аутсорсинга."""

    page_number: int = Field(description="Номер страницы (1-based)", alias="pageNumber", ge=1)
    page_size: int = Field(description="Размер страницы", alias="pageSize", ge=1, le=1000)


class OutsourcingApplicationsFilter(BaseModel):
    """Схема фильтра для заявок аутсорсинга."""

    id: str = Field(description="Идентификатор фильтра (shop, direction, typeWork)")
    value: str = Field(description="Значение фильтра")


class OutsourcingApplicationsOrder(BaseModel):
    """Схема сортировки для заявок аутсорсинга."""

    id: str = Field(description="Идентификатор поля для сортировки")
    asc: bool = Field(description="Направление сортировки (true - по возрастанию)")


class OutsourcingApplicationsSearchBody(BaseModel):
    """Схема тела запроса для поиска заявок аутсорсинга."""

    date_from: str = Field(description="Период с...", alias="dateFrom")
    date_to: str = Field(description="Период по...", alias="dateTo")
    pagination: OutsourcingApplicationsPagination = Field(description="Параметры пагинации")
    filter: Optional[List[OutsourcingApplicationsFilter]] = Field(default=[], description="Фильтры для поиска")
    order: Optional[List[OutsourcingApplicationsOrder]] = Field(default=[], description="Параметры сортировки")


class OutsourcingApplicationSplitBody(OutsourcingApplicationAddDayBody):
    pass
