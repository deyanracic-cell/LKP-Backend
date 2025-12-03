import datetime
import enum
from typing import ClassVar, Dict, List, Optional, Union

from pydantic import BaseModel, Field, ValidationInfo, field_validator

from core.api.apps.comm.schemas.data import Value
from core.api.apps.outsourcing.exceptions import OutsourcingNotValidExcelException
from core.base.data import ObjectData
from core.base.schemas.odm.core import BaseModelSchemaODM


class GenderType(enum.Enum):
    ANY = "ANY"
    MALE = "MALE"
    FEMALE = "FEMALE"


class GenderTypeOut(enum.Enum):
    ANY = "Любой"
    MALE = "М"
    FEMALE = "Ж"


class OutsourcingApplicationData(BaseModelSchemaODM):
    date: Optional[datetime.date] = Field(description="Дата")
    time_start: Optional[datetime.time] = Field(None, description="Время начала", alias="timeStart")
    time_end: Optional[datetime.time] = Field(None, description="Время окончания", alias="timeEnd")
    comment: str = Field(description="Комментарий")
    count_fact: int = Field(description="Потребность факт", alias="countFact")
    count_plan: int = Field(description="Потребность план", alias="countPlan")
    guid_task: str = Field(description="идентификатор заявки", alias="guidTask")
    guid_string_task: str = Field(description="идентификатор строки заявки", alias="guidStringTask")
    gender: GenderTypeOut | None = Field(GenderTypeOut.ANY, description="Рекомендуемый пол сотрудника")
    guid_employee: str = Field(description="идентификатор сотрудника", alias="guidEmployee")
    employee: str = Field(description="ФИО сотрудника")
    change_plan: bool = Field(alias="changePlan")

    @field_validator("gender", mode="before")
    def check_gender(cls, value):
        if not value:
            return GenderTypeOut.ANY
        gender = {
            GenderType.ANY.value: GenderTypeOut.ANY,
            GenderType.MALE.value: GenderTypeOut.MALE,
            GenderType.FEMALE.value: GenderTypeOut.FEMALE,
        }
        return gender.get(value, GenderTypeOut.ANY)


class OutsourcingApplicationsData(BaseModelSchemaODM):
    shop: ObjectData = Field(description="Магазин")
    direction: ObjectData = Field(description="Направление")
    type_work: ObjectData = Field(description="Тип работы", alias="typeWork")
    guid_string_task: str | None = Field(
        "",
        description="идентификатор строки заявки",
        alias="guidStringTask",
    )
    outsourcing_application: List[OutsourcingApplicationData] = Field(
        description="Список дат в периоде", alias="outsourcingApplication"
    )
    comment: str | None = Field("", description="Комментарий")
    gender: GenderTypeOut | None = Field("", description="Список рекомендуемых полов сотрудников")

    @field_validator("gender", mode="before")
    def check_gender(cls, value):
        if not value:
            return GenderTypeOut.ANY
        gender = {
            GenderType.ANY.value: GenderTypeOut.ANY,
            GenderType.MALE.value: GenderTypeOut.MALE,
            GenderType.FEMALE.value: GenderTypeOut.FEMALE,
        }
        return gender.get(value, GenderTypeOut.ANY)

    @classmethod
    @field_validator("guid_string_task", mode="before")
    def fill_guid_string_task_from_children(cls, value, values):
        if value:
            return value
        children = values.get("outsourcing_application")
        if not children:
            return ""
        first = children[0]
        if isinstance(first, dict):
            return first.get("guidStringTask", "") or ""
        inner = getattr(first, "guid_string_task", None)
        return inner or ""


class OutsourcingEmployeeData(BaseModel):
    employee: str = Field(description="Сотрудник")
    employee_guid: str = Field(description="ГУИД сотрудника", alias="employeeGuid")
    inn: Optional[str] = None
    firstname: str
    surname: str
    patronymic: str
    birthdate: Optional[datetime.date] = None
    passport_series: str = Field(alias="passportSeries")
    passport_number: str = Field(alias="passportNumber")
    address: Optional[str] = Field("")
    phone: Optional[str] = Field("")
    file_data: Optional[str] = Field("", alias="fileData")
    city: str = Field(description="Город")
    city_guid: str = Field(description="ГУИД города", alias="cityGuid")
    guid_unreliable: str = Field(description="ГУИД сотрудника в базе НБС", alias="guidUnreliable")
    check_id: str = Field(description="Идентификатор проверки в базе НБС", alias="checkID")
    status: Optional[str] = Field("", description="Статус проверки СБ")
    status_name: Optional[str] = Field("", description="Имя статуса проверки СБ", alias="statusName")
    reason_for_revision: Optional[str] = Field(
        "", description="Причина отправки на доработку", alias="reasonForRevision"
    )
    date: Optional[datetime.date] = Field(description="Дата применения")
    old_surname: str = Field("", alias="oldSurname")
    passport_issue_date: str = Field(alias="passportIssueDate")
    document_type: Optional[str] = Field(None, description="Тип документа", alias="documentType")


class OutsourcingEmployeeExcelData(BaseModel):
    surname: str
    old_surname: str = ""
    firstname: str
    patronymic: str
    birthdate: datetime.date
    passport_series: str
    passport_number: str
    passport_issue_date: datetime.date
    inn: str
    phone: str
    address: str
    city: str
    file_data: Optional[str] = None
    document_type: Optional[str] = None

    @classmethod
    @field_validator("passport_series", "passport_number", "phone", "inn", mode="before")
    def validate_str(cls, value):
        return str(value)

    field_translations: ClassVar[Dict[str, str]] = {
        "surname": "Фамилия",
        "old_surname": "Старая фамилия",
        "firstname": "Имя",
        "patronymic": "Отчество",
        "birthdate": "Дата рождения",
        "document_type": "Вид документа",
        "passport_series": "Серия паспорта",
        "passport_number": "Номер паспорта",
        "passport_issue_date": "Дата выдачи паспорта",
        "inn": "ИНН",
        "phone": "Телефон",
        "address": "Адрес",
        "city": "Город",
        "file_data": "Фото",
    }

    @classmethod
    @field_validator(
        "surname",
        "firstname",
        "patronymic",
        "passport_series",
        "passport_number",
        "document_type",
        "inn",
        "phone",
        "address",
        "city",
        "file_data",
        mode="before",
    )
    def not_empty_string(cls, v, info):
        if isinstance(v, str) and not v.strip():
            raise OutsourcingNotValidExcelException(
                f"Поле '{cls.field_translations[info.field_name]}' не может быть пустой строкой"
            )
        return v

    @classmethod
    @field_validator("birthdate", "passport_issue_date", mode="before")
    def check_date_not_empty_and_type(cls, v, info: ValidationInfo):
        if v is None or not v:
            raise ValueError(f"Поле '{cls.field_translations[info.field_name]}' обязательно для заполнения")
        if isinstance(v, str):
            try:
                return datetime.datetime.strptime(v, "%d.%m.%Y").date()
            except ValueError:
                raise ValueError(
                    f"Ошибка заполнения: поле '{cls.field_translations[info.field_name]}' Неверная дата: {v}"
                )
        if not isinstance(v, (datetime.date, datetime.datetime)):
            raise ValueError(
                f"Ошибка заполнения: поле '{cls.field_translations[info.field_name]}' должно быть датой. "
                f"Неверная дата: {v}"
            )
        if isinstance(v, datetime.datetime):
            return v.date()
        return v

    @field_validator("document_type")
    def validate_document_type(cls, v):
        allowed_values = ["Паспорт гражданина РФ", "Иностранный паспорт"]
        if v not in allowed_values:
            raise OutsourcingNotValidExcelException(
                f"Поле 'Вид документа' может содержать только значения: {', '.join(allowed_values)}. " f"Заполнено: {v}"
            )
        return v

    def clean_spaces(self):
        # Убираем все пробелы в полях: серия паспорта, номер паспорта, телефон, город
        self.passport_series = self.passport_series.replace(" ", "")
        self.passport_number = self.passport_number.replace(" ", "")
        self.inn = self.inn.replace(" ", "")
        self.phone = self.phone.replace(" ", "")
        # Убираем пробелы только в начале и конце в полях: фамилия, старая фамилия, имя, отчество
        self.surname = self.surname.strip()
        self.old_surname = self.old_surname.strip()
        self.firstname = self.firstname.strip()
        self.patronymic = self.patronymic.strip()
        self.address = self.address.strip()
        self.city = self.city.strip()
        self.document_type = self.document_type.strip()


class OutsourcingPretensionData(BaseModelSchemaODM):
    shop: ObjectData = Field(description="Магазин")
    date: Optional[datetime.date] = Field(description="Дата")
    guid: str = Field(description="GUID")
    name: str = Field(description="Документ")
    number: str = Field(description="Номер Документа")
    status: str = Field(description="Статус")
    responsible: str = Field(description="Ответственный")


class OutsourcingEmployeesWorkTypeData(BaseModelSchemaODM):
    guid: str = Field(description="Гуид типа работ")
    value: str


class OutsourcingEmployeesWorkTimeData(BaseModelSchemaODM):
    date: Optional[datetime.date] = Field(description="Дата")
    employee: ObjectData = Field(description="Сотрудник")
    direction: ObjectData = Field(description="Направление")
    type_work: ObjectData = Field(description="Вид работ", alias="typeWork")
    count_fact: int = Field(description="Кол-во часов, факт", alias="countFact")
    count_pretension: Optional[int] = Field(description="Кол-во часов, в претензии", alias="countPretension")


class ApplicationAttachmentsListData(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор", alias="id")
    name: str = Field(description="Наименование", alias="name")
    date: str = Field(description="Дата", alias="date")
    author: str = Field(description="Автор", alias="author")


class IdData(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор заявки", alias="id")


class OutsourcingPretensionInfoData(OutsourcingPretensionData):
    employees: List[OutsourcingEmployeesWorkTimeData] = Field(description="Данные по сотрудникам")
    date_from: Optional[datetime.date] = Field(description="Дата", alias="dateFrom")
    date_to: Optional[datetime.date] = Field(description="Дата", alias="dateTo")
    comment: str = Field(description="Комментарий")
    can_edit: bool = Field(description="Можно редактировать претензию", alias="canEdit")
    can_send_to_approve: bool = Field(description="Можно отправить на согласование претензию", alias="canSendToApprove")


class OutsourcingPagesInfo(BaseModelSchemaODM):
    """Схема информации о пагинации от 1С."""

    total: Optional[int] = Field(description="Общее количество записей")
    current_page: Optional[int] = Field(description="Текущая страница", alias="currentPage")
    pages_count: Optional[int] = Field(description="Общее количество страниц", alias="pagesCount")
    has_next: Optional[bool] = Field(description="Есть ли следующая страница", alias="hasNext")
    has_prev: Optional[bool] = Field(description="Есть ли предыдущая страница", alias="hasPrev")
    per_page: Optional[int] = Field(description="Записей на странице", alias="perPage")


class OutsourcingApplicationsWithPagesData(BaseModelSchemaODM):
    """Схема ответа с заявками и информацией о пагинации."""

    applications: List[OutsourcingApplicationsData] = Field(description="Список заявок аутсорсинга")
    pages_info: Optional[OutsourcingPagesInfo] = Field(None, description="Информация о пагинации", alias="pagesInfo")


class OutsourcingStatisticData(BaseModelSchemaODM):
    creating: Optional[int] = Field(description="Кол-во созданных заявок")
    to_be_agreed: Optional[int] = Field(description="Кол-во заявок, требующих согласование", alias="toBeAgreed")


class OutsourcingApplicationDayEmployeeData(BaseModelSchemaODM):
    time_start: Optional[datetime.time] = Field(description="Время начала работы", alias="timeStart")
    time_end: Optional[datetime.time] = Field(description="Время окончания работы", alias="timeEnd")
    employee: ObjectData = Field(description="Сотрудник")
    comment: str = Field(description="Комментарий")
    guid_string_task: str = Field(description="идентификатор строки заявки", alias="guidStringTask")
    note: Optional[str] = Field(None, description="Примечание")
    time_work: Optional[float] = Field(default=None, description="Время работы ", alias="timeWork")
    time_break: Optional[float] = Field(default=None, description="Время перерыва", alias="timeBreak")


class OutsourcingEmployeeStatus(enum.Enum):
    WAITING_CHECKING = Value(id="WAITING_CHECKING", value="Ожидание проверки СБ")
    REJECTION = Value(id="REJECTION", value="Неблагонадежный")
    VERIFICATION_PASSED = Value(id="VERIFICATION_PASSED", value="Благонадежный")
    REVISION = Value(id="REVISION", value="Отправлено на доработку")
    UNKNOWN = Value(id="UNKNOWN", value="Ошибка проверки СБ, обратитесь в Техподдержку поставщиков")


class OutsourcingEmployeeStatusData(BaseModelSchemaODM):
    id: str
    guid_unreliable: str = Field(description="ГУИД сотрудника в базе НБС")
    employee: str = Field(description="Сотрудник")
    status: OutsourcingEmployeeStatus = Field(description="Статус сотрудника")
    rejection_reason: str | None = Field(description="Причина отказа", alias="rejectionReason")
    reason_for_revision: str | None = Field(description="Причина отправки на доработку", alias="reasonForRevision")


class OutsourcingUnreliableEmployee(BaseModel):
    inn: str
    email: str
    firstname: str
    surname: str
    patronymic: str
    birthdate: str
    series: str
    number: str
    regAddress: Optional[str] = ""
    phone_number: str = ""
    fileData: Optional[str] = ""
    guid_unreliable: str = ""
    checkID: str = ""
    old_surname: str = ""
    document_date: str
    old_surname_date: str = str(datetime.datetime.now().isoformat())
    document_type: Optional[str] = ""


class OutsourcingStore(BaseModel):
    store: str


class OutsourcingTypeWorks(BaseModel):
    type_work: str = Field(alias="typeWork")


class OutsourcingEmployees(BaseModel):
    employee: str


class OutsourcingCity(BaseModel):
    city: str


class OutsourcingDirection(BaseModel):
    direction: str


class OutsourcingSheetCompletedReportHeader(BaseModel):
    hour_day: Union[int, float] = Field(alias="hourDay")
    hour_night: Union[int, float] = Field(alias="hourNight")


class OutsourcingSheetCompletedReportDay(BaseModel):
    day_num: int = Field(alias="dayNum")
    day: Union[int, float]
    night: Union[int, float]
    attendance: bool = True


class OutsourcingSheetCompletedReportRow(BaseModel):
    division: str
    direction: str
    employee: str
    employee_name: str = Field(alias="employeeName")
    typeWork: str
    typeWorkName: str
    unit: str
    total_day: Union[int, float] = Field(alias="totalDay")
    total_night: Union[int, float] = Field(alias="totalNight")
    days: List[OutsourcingSheetCompletedReportDay]


class OutsourcingSheetCompletedReport(BaseModel):
    report_header: OutsourcingSheetCompletedReportHeader = Field(alias="reportHeader")
    rows: List[OutsourcingSheetCompletedReportRow]


class OutsourcingSheetCompletedReportData(BaseModel):
    date_from: datetime.datetime = Field(alias="dateFrom")
    date_to: datetime.datetime = Field(alias="dateTo")
    reports: List[OutsourcingSheetCompletedReport]


class OutsourcingSheetCompletedReportParams(BaseModel):
    separate: int
    date_from: datetime.datetime = Field(alias="dateFrom")
    date_to: datetime.datetime = Field(alias="dateTo")
    stores: List[OutsourcingStore]
    type_works: List[OutsourcingTypeWorks] = Field(alias="typeWorks")
    employees: List[OutsourcingEmployees]


class OutsourcingPlanFactDivergenceDayReportData(BaseModel):
    date: datetime.datetime
    employee_plan: float = Field(alias="employeePlan")
    employee_fact: float = Field(alias="employeeFact")
    hours_plan: float = Field(alias="hoursPlan")
    hours_fact: float = Field(alias="hoursFact")


class OutsourcingPlanFactDivergenceRowReportData(BaseModel):
    store: str
    store_emp_plan: float = Field(alias="storeEmpPlan")
    store_emp_fact: float = Field(alias="storeEmpFact")
    store_hours_plan: float = Field(alias="storeHoursPlan")
    store_hours_fact: float = Field(alias="storeHoursFact")
    days: List[OutsourcingPlanFactDivergenceDayReportData]


class OutsourcingPlanFactDivergenceReportHeader(BaseModel):
    date_from: datetime.datetime | None = Field(None, alias="dateFrom")
    date_to: datetime.datetime | None = Field(None, alias="dateTo")
    total_hours_plan: float = Field(alias="hoursTotalPlan")
    total_hours_fact: float = Field(alias="hoursTotalFact")
    total_days: List[OutsourcingPlanFactDivergenceDayReportData] = Field(default_factory=list, alias="totalDays")


class OutsourcingPlanFactDivergenceReport(BaseModel):
    report_header: OutsourcingPlanFactDivergenceReportHeader = Field(alias="reportHeader")
    rows: List[OutsourcingPlanFactDivergenceRowReportData]


class OutsourcingPlanFactDivergenceReportParams(BaseModel):
    date_from: datetime.datetime = Field(alias="dateFrom")
    date_to: datetime.datetime = Field(alias="dateTo")
    stores: List[OutsourcingStore]
    type_works: List[OutsourcingTypeWorks] = Field(alias="typeWorks")
    cities: List[OutsourcingCity]
    directions: List[OutsourcingDirection]


class OutsourcingEmployeeUnreliableData(BaseModel):
    inn: str
    passport_series: str = Field(alias="passportSeries")
    passport_number: str = Field(alias="passportNumber")
    guid_unreliable: str = Field("", alias="guidUnreliable")
    check_id: str = Field("", alias="checkID")


class OutsourcingQualityReportDay(BaseModel):
    rating: int = Field(description="", alias="rating")
    date: datetime.datetime = Field(description="", alias="date")
    shop_name: str = Field(description="", alias="shopName")


class OutsourcingQualityReportRow(BaseModel):
    employee_name: str = Field(description="", alias="employeeName")
    employee_id: str = Field(description="", alias="employeeId")
    type_work_name: str = Field(description="", alias="typeWorkName")
    type_work_id: str = Field(description="", alias="typeWorkId")
    days: List[OutsourcingQualityReportDay]


class OutsourcingQualityReportData(BaseModel):
    date_from: datetime.datetime = Field(description="Начало периода отчета", alias="dateFrom")
    date_to: datetime.datetime = Field(description="Конец периода отчета", alias="dateTo")
    rows: List[OutsourcingQualityReportRow]


class OutsourcingApplicationComplete(BaseModelSchemaODM):
    status: bool = Field(description="", alias="status")


class OutsourcingApplicationSplit(BaseModelSchemaODM):
    res: str = Field(description="", alias="status")
