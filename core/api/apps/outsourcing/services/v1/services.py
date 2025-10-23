import abc
from datetime import datetime
from typing import Dict, Iterable, List

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.schemas.body import (
    OutsourcingAddPretensionBody,
    OutsourcingApplicationAddDayBody,
    OutsourcingApplicationAddRowBody,
    OutsourcingApplicationCompleteBody,
    OutsourcingApplicationsFilter,
    OutsourcingApplicationsOrder,
    OutsourcingAttachmentsAdd,
    OutsourcingEmployee,
)
from core.api.apps.outsourcing.schemas.data import (
    ApplicationAttachmentsListData,
    OutsourcingApplicationDayEmployeeData,
    OutsourcingApplicationSplit,
    OutsourcingApplicationsWithPagesData,
    OutsourcingCity,
    OutsourcingDirection,
    OutsourcingEmployeeData,
    OutsourcingEmployees,
    OutsourcingEmployeeStatusData,
    OutsourcingEmployeesWorkTypeData,
    OutsourcingPlanFactDivergenceReport,
    OutsourcingPretensionData,
    OutsourcingPretensionInfoData,
    OutsourcingQualityReportData,
    OutsourcingSheetCompletedReportData,
    OutsourcingStatisticData,
    OutsourcingStore,
    OutsourcingTypeWorks,
)


class OutsourcingService(abc.ABC):
    @abc.abstractmethod
    async def get_applications(
        self,
        supplier_id: str,
        date_from: str | None = None,
        date_to: str | None = None,
        stores: str | None = None,
        type_work: str | None = None,
        direction: str | None = None,
        guid_string_task: str | None = None,
        start: int | None = None,
        size: int | None = None,
    ) -> OutsourcingApplicationsWithPagesData:
        """Метод для получения заявки на аутсорс"""

    @abc.abstractmethod
    async def get_applications_with_filters(
        self,
        supplier_id: str,
        date_from: str,
        date_to: str,
        filters: List[OutsourcingApplicationsFilter],
        order: List[OutsourcingApplicationsOrder],
        start: int,
        size: int,
    ) -> OutsourcingApplicationsWithPagesData:
        """Метод для получения заявок на аутсорс с фильтрацией и сортировкой"""

    @abc.abstractmethod
    async def get_application_day_employees(
        self,
        supplier_id: str,
        date_start: str,
        date_end: str,
        gender: str,
        store: str,
        type_work: str,
        direction: str,
        guid_task: str,
    ) -> List[OutsourcingApplicationDayEmployeeData]:
        """Метод для получения сотрудников в заявке на день на аутсорс"""

    @abc.abstractmethod
    async def add_application_row(self, supplier_id: str, body: OutsourcingApplicationAddRowBody, user: User) -> bool:
        """Метод для добавления сотрудников на строку"""

    @abc.abstractmethod
    async def add_application_day(self, supplier_id: str, body: OutsourcingApplicationAddDayBody, user: User) -> bool:
        """Метод для добавления сотрудников на день"""

    @abc.abstractmethod
    async def get_outsourcing_statistic(self, supplier_id: str) -> OutsourcingStatisticData:
        """Метод для получения статистики сервиса"""

    @abc.abstractmethod
    async def get_employees_work_type(self) -> OutsourcingEmployeesWorkTypeData:
        """Метода для получения списка работ сотрудников"""

    @abc.abstractmethod
    async def add_application_complete(
        self, supplier_id: str, body: OutsourcingApplicationCompleteBody, user: User
    ) -> bool:
        """Метод для завершения работы с заявкой"""

    @abc.abstractmethod
    async def add_application_day_split(
        self, supplier_id, body: OutsourcingApplicationAddDayBody, user: User
    ) -> OutsourcingApplicationSplit:
        """Метод для разбиения заявки на несколько сотрудников"""


class OutsourcingPretensionService(abc.ABC):
    @abc.abstractmethod
    async def get_pretensions(
        self,
        supplier_id: str,
        date_from=None,
        date_to=None,
        stores: str | None = None,
        pretension_guid: str | None = None,
    ) -> List[OutsourcingPretensionData]:
        """Метод для получения списка претензий"""

    @abc.abstractmethod
    async def get_pretension_info(self, pretension_id: str) -> OutsourcingPretensionInfoData:
        """Метод для получения полной информации по претензии"""

    @abc.abstractmethod
    async def add_pretension(self, supplier_id: str, body: OutsourcingAddPretensionBody, user: User) -> str:
        """Метод для добавления претензии"""

    @abc.abstractmethod
    async def send_to_approve_pretension(self, pretension_id: str, user: User):
        """Метод для отправления претензии на согласование"""

    @abc.abstractmethod
    async def get_pretension_attachments(
        self, application_id: str, file_id: str = None
    ) -> List[ApplicationAttachmentsListData]:
        """Метод для получения списка файлов"""

    @abc.abstractmethod
    async def post_pretension_attachment(self, application_id: str, body: OutsourcingAttachmentsAdd) -> str:
        """Метод для прикрепления файла"""

    @abc.abstractmethod
    async def del_pretension_attachment(self, application_id: str, file_id: str, user: User):
        """Метод для удаления файла"""


class OutsourcingUnreliableService(abc.ABC):
    @abc.abstractmethod
    async def unreliable_employee_status(self, employee: OutsourcingEmployeeData) -> OutsourcingEmployeeStatusData:
        """Возвращает статус БНС сотрудника"""

    @abc.abstractmethod
    async def unreliable_employee_statuses(
        self, employees: Iterable[OutsourcingEmployeeData]
    ) -> Dict[str, OutsourcingEmployeeStatusData]:
        """Возвращает статусы БНС сотрудников"""

    @abc.abstractmethod
    async def run_check_unreliable(self, user: User, employee: OutsourcingEmployee) -> OutsourcingEmployeeStatusData:
        """Запускает проверку сотрудника в СБ через базу БНС"""

    @abc.abstractmethod
    async def unreliable_employee_update_photo(self, photo: str, guid: str):
        """Обновляет фото сотрудника в базе БНС"""


class OutsourcingEmployeeService(abc.ABC):
    @abc.abstractmethod
    async def get_employees(
        self, supplier_id: str, stores: str | None = None, employee_guid: str | None = None, return_files: bool = True
    ) -> List[OutsourcingEmployeeData]:
        """Метод для получения сотрудников аутсорс"""

    @abc.abstractmethod
    async def add_employee(
        self, supplier_id: str, employee: OutsourcingEmployee, user: User
    ) -> List[OutsourcingEmployeeData]:
        """Метод для добавления сотрудников аутсорс"""

    @abc.abstractmethod
    async def load_employees_template(self) -> str:
        """Метод для скачивания шаблона для загрузки сотрудников в формате excel"""

    @abc.abstractmethod
    async def add_employees_excel(self, supplier_id: str, data: str, user: User) -> List[OutsourcingEmployeeData]:
        """Метод для добавления сотрудников аутсорс из файла excel"""

    @abc.abstractmethod
    async def delete_employee(self, supplier_id: str, employee_guid: str, user: User) -> bool:
        """Метод для деактивации сотрудника"""

    @abc.abstractmethod
    async def employee_unreliable_status(self, supplier_id: str, employee_guid: str) -> OutsourcingEmployeeStatusData:
        """Метод для получения статуса сотрудника в базе неблагонадежных сотрудников"""

    @abc.abstractmethod
    async def employee_unreliable_statuses_by_guids(
        self, supplier_id: str, employee_guids: List[str]
    ) -> Dict[str, OutsourcingEmployeeStatusData]:
        """Метод для получения статусов сотрудников в базе неблагонадежных сотрудников по гуидам"""

    @abc.abstractmethod
    async def employee_unreliable_statuses_by_employees(
        self, employees: Iterable[OutsourcingEmployeeData]
    ) -> Dict[str, OutsourcingEmployeeStatusData]:
        """Метод для получения статусов сотрудников в базе неблагонадежных сотрудников по списку сотрудников"""

    @abc.abstractmethod
    async def get_employees_work_time(
        self, supplier_id: str, date_from=None, date_to=None, store: str | None = None, pretension_guid: str = None
    ):
        """Получает время работы сотрудника"""

    @abc.abstractmethod
    async def update_employee(
        self, employee_guid: str, employee: OutsourcingEmployee, user: User
    ) -> List[OutsourcingEmployeeData]:
        """Метод для обновления сотрудников аутсорс"""


class SheetCompletedReportService(abc.ABC):
    @abc.abstractmethod
    async def report(
        self,
        supplier_id: str,
        separate: int,
        date_from: datetime,
        date_to: datetime,
        stores: List[OutsourcingStore],
        type_works: List[OutsourcingTypeWorks],
        employees: List[OutsourcingEmployees],
    ) -> OutsourcingSheetCompletedReportData:
        """Метод, получающий данные отчёта 'Лист учета оказанных услуг'"""

    @abc.abstractmethod
    def convert_to_timezone_plus_10(self, dt: datetime) -> datetime:
        """Метод преобразующий часовой пояс под 1С"""


class PlanFactDivergenceReportService(abc.ABC):
    @abc.abstractmethod
    async def report(
        self,
        supplier_id: str,
        date_from: datetime,
        date_to: datetime,
        stores: List[OutsourcingStore],
        type_works: List[OutsourcingTypeWorks],
        cities: List[OutsourcingCity],
        directions: List[OutsourcingDirection],
    ) -> OutsourcingPlanFactDivergenceReport:
        """Метод, получающий данные отчёта 'Отчет расхождение план-факт'"""


class QualityOfWorkReportService(abc.ABC):
    @abc.abstractmethod
    async def report(
        self,
        supplier_id: str,
        date_from: datetime,
        date_to: datetime,
        stores: List[str],
        type_works: List[str],
        employees: List[str],
    ) -> OutsourcingQualityReportData:
        """Метод, получающий данные отчета 'Оценка качества работ'"""
