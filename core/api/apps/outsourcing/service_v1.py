import abc
import asyncio
import dataclasses
import json
from typing import List, Dict, Iterable, Optional

from core.api.apps.auth.models import User
from core.api.apps.comm.service_v1 import CommService
from core.api.apps.outsourcing.exceptions import OutsourcingException, OutsourcingBadStatusException, \
    OutsourcingManyPassportException, OutsourcingErrorCheckBNSException
from core.api.apps.outsourcing.mappers import add_employee_to_unreliable_employee, upload_data_to_employee
from core.api.apps.outsourcing.schemas.body import OutsourcingEmployee, \
    OutsourcingAddPretensionBody, OutsourcingAttachmentsAdd, OutsourcingApplicationAddRowBody, \
    OutsourcingApplicationAddDayBody
from core.api.apps.outsourcing.schemas.data import OutsourcingApplicationsData, OutsourcingEmployeeData, \
    OutsourcingEmployeesWorkTimeData, ApplicationAttachmentsListData, OutsourcingPretensionData, \
    OutsourcingPretensionInfoData, OutsourcingStatisticData, OutsourcingApplicationDayEmployeeData, \
    OutsourcingEmployeeStatusData, OutsourcingEmployeeStatus, OutsourcingEmployeeExcelData
from core.srv.config import LKP_1C_URL
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult
from core.srv.services.excel.services import ExcelReaderService


class AbstractOutsourcing(abc.ABC):
    @abc.abstractmethod
    async def get_applications(self, supplier_id: str,
                               date_from: str = None, date_to: str = None, stores: str = None, type_work: str = None,
                               direction: str = None, guid_string_task: str = None) -> \
            List[OutsourcingApplicationsData]:
        """Метод для получения заявки на аутсорс"""

    @abc.abstractmethod
    async def get_application_day_employees(self, supplier_id: str,
                                            date: str, store: str, type_work: str,
                                            direction: str, guid_task: str) -> \
            List[OutsourcingApplicationDayEmployeeData]:
        """Метод для получения сотрудников в заявке на день на аутсорс"""

    @abc.abstractmethod
    async def add_application_row(self, supplier_id: str, body: OutsourcingApplicationAddRowBody, user: User) -> bool:
        """Метод для добавления сотрудников на строку"""

    @abc.abstractmethod
    async def add_application_day(self, supplier_id: str, body: OutsourcingApplicationAddDayBody, user: User) -> bool:
        """Метод для добавления сотрудников на день"""

    @abc.abstractmethod
    async def get_employees(self, supplier_id: str, stores: str = None, employee_guid: str = None) -> \
            List[OutsourcingEmployeeData]:
        """Метод для получения сотрудников аутсорс"""

    @abc.abstractmethod
    async def add_employee(self, supplier_id: str, employee: OutsourcingEmployee, user: User) -> \
            List[OutsourcingEmployeeData]:
        """Метод для добавления сотрудников аутсорс"""

    @abc.abstractmethod
    async def load_employees_template(self) -> str:
        """Метод для скачивания шаблона для загрузки сотрудников в формате excel"""

    @abc.abstractmethod
    async def add_employees_excel(self, supplier_id: str, data: str, user: User) -> \
            List[OutsourcingEmployeeData]:
        """Метод для добавления сотрудников аутсорс из файла excel"""

    @abc.abstractmethod
    async def delete_employee(self, supplier_id: str, employee_guid: str, user: User) -> bool:
        """Метод для деактивации сотрудника"""

    @abc.abstractmethod
    async def get_pretensions(self, supplier_id: str, date_from=None, date_to=None, stores: str = None,
                              pretension_guid: str = None) -> List[OutsourcingPretensionData]:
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
    async def get_employees_work_time(self, supplier_id: str,
                                      date_from: str = None, date_to: str = None, stores: str = None,
                                      pretension_guid: str = None) -> \
            List[OutsourcingEmployeesWorkTimeData]:
        """Метод для получения списка сотрудников  и вид работ по направлению за указанный период на магазине"""

    @abc.abstractmethod
    async def get_pretension_attachments(self, application_id: str, file_id: str = None) \
            -> List[ApplicationAttachmentsListData]:
        """Метод для получения списка файлов"""

    @abc.abstractmethod
    async def post_pretension_attachment(self, application_id: str, body: OutsourcingAttachmentsAdd) -> str:
        """Метод для прикрепления файла"""

    @abc.abstractmethod
    async def del_pretension_attachment(self, application_id: str, file_id: str, user: User):
        """Метод для удаления файла"""

    @abc.abstractmethod
    async def get_outsourcing_statistic(self, supplier_id: str) -> OutsourcingStatisticData:
        """Метод для получения статистики сервиса"""

    @abc.abstractmethod
    async def employee_unreliable_status(self, supplier_id: str, employee_guid: str) -> OutsourcingEmployeeStatusData:
        """Метод для получения статуса сотрудника в базе неблагонадежных сотрудников"""

    @abc.abstractmethod
    async def employee_unreliable_statuses_by_guids(self, supplier_id: str, employee_guids: Iterable[str]) \
            -> Dict[str, OutsourcingEmployeeStatusData]:
        """Метод для получения статусов сотрудников в базе неблагонадежных сотрудников по гуидам"""

    @abc.abstractmethod
    async def employee_unreliable_statuses_by_employees(self, employees: Iterable[OutsourcingEmployeeData]) \
            -> Dict[str, OutsourcingEmployeeStatusData]:
        """Метод для получения статусов сотрудников в базе неблагонадежных сотрудников по списку сотрудников"""

    async def run_check_unreliable(self, user: User, employee: OutsourcingEmployee) \
            -> OutsourcingEmployeeStatusData:
        """Метод для запуска проверки сотрудника в базе неблагонадежных сотрудников"""


@dataclasses.dataclass
class OutsourcingService(AbstractOutsourcing):
    _client1C: AbstractClient1c
    _client_unreliable: AbstractClient1c
    _client_excel: ExcelReaderService
    _comm_service: CommService
    _cities: Optional[Dict[str, str]]

    @staticmethod
    def _add_parameter(name: str, value, params):
        if value and value != 'None' and value != 'undefined':
            params[name] = value
        return params

    @staticmethod
    def _add_user_body(body, user: User) -> Dict:
        return {**body.dict(),
                "user_uuid": user.UUID,
                "user_login": user.login
                }

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, (Dict, List)) and content.status_code == 400:
            raise OutsourcingException(*json.loads(content.body).get('messages'))

        if isinstance(content, dict) and content.get('error'):
            raise OutsourcingException(*content.get('messages'))

    async def get_applications(self, supplier_id, date_from=None, date_to=None, stores=None, type_work=None,
                               direction=None, guid_string_task=None):
        params = {}
        # raise OutsourcingException('tes/t')
        # raise Exception(f'при получении данных произошла ошибка')
        params = self._add_parameter('dateFrom', date_from, params)
        params = self._add_parameter('dateTo', date_to, params)
        params = self._add_parameter('stores', stores, params)
        params = self._add_parameter('typeWork', type_work, params)
        params = self._add_parameter('direction', direction, params)
        # params = self._add_parameter('guidStringTask', guid_string_task, params)
        url = f'{LKP_1C_URL}outsourcing/applications/{supplier_id}/'
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')

    async def get_application_day_employees(self, supplier_id: str,
                                            date: str, store: str, type_work: str,
                                            direction: str, guid_task: str):
        params = {}
        params = self._add_parameter('date', date, params)
        params = self._add_parameter('store', store, params)
        params = self._add_parameter('typeWork', type_work, params)
        params = self._add_parameter('direction', direction, params)
        params = self._add_parameter('guidTask', guid_task, params)
        url = f'{LKP_1C_URL}outsourcing/application/employees/{supplier_id}/'
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')

    async def add_application_row(self, supplier_id, body: OutsourcingApplicationAddRowBody, user: User):
        url = f'{LKP_1C_URL}outsourcing/applications/{supplier_id}/'
        content = await self._client1C.post(url, keys_to_camelcase(self._add_user_body(body, user)))
        self._validate(content)
        return True

    async def add_application_day(self, supplier_id, body: OutsourcingApplicationAddDayBody, user: User):
        employee_guids = [employee.employee for employee in body.employees]
        statuses = await self.employee_unreliable_statuses_by_guids(supplier_id, employee_guids)

        errors = []
        for result in statuses:
            if statuses[result].status != OutsourcingEmployeeStatus.VERIFICATION_PASSED:
                errors.append(f'{statuses[result].employee}: {statuses[result].status.value.value}')

        if errors:
            raise OutsourcingBadStatusException('.  \n'.join(errors))

        url = f'{LKP_1C_URL}outsourcing/applications/day/{supplier_id}/'
        content = await self._client1C.post(url, keys_to_camelcase(self._add_user_body(body, user)))
        self._validate(content)

        return True

    async def get_employees(self, supplier_id, stores=None, employee_guid=None):
        employees = await self._get_employees(supplier_id, stores, employee_guid)
        try:
            statuses = await self.employee_unreliable_statuses_by_employees(employees)
            for employee in employees:
                status_data = statuses[employee.employee_guid]
                employee.status = status_data.status.value.value \
                    if status_data else OutsourcingEmployeeStatus.UNKNOWN.value.value
        except Exception as e:
            print(e.args)

        return employees

    async def add_employee(self, supplier_id, employee: OutsourcingEmployee, user: User):
        check_result = await self.run_check_unreliable(user, employee)

        data: Dict = keys_to_camelcase(self._add_user_body(employee, user))
        data["guidUnreliable"] = check_result.guid_unreliable

        employees_1c = await self._add_employee_to_1c(supplier_id, data)
        for employee in employees_1c:
            employee['guidUnreliable'] = check_result.guid_unreliable

        return employees_1c

    async def load_employees_template(self) -> str:
        return ''

    async def add_employees_excel(self, supplier_id, data, user: User):
        employees_data = \
            await self._client_excel.read_base64(data, OutsourcingEmployeeExcelData, 'employees', True)
        cities = await self._get_cities(user.current_supplier['id'])

        employees: List[OutsourcingEmployee] = [upload_data_to_employee(d, cities.get(d.city)) for d in employees_data]

        tasks = [self.run_check_unreliable(user, employee) for employee in employees]
        results = await asyncio.gather(*tasks)

        data: List[Dict] = [keys_to_camelcase(self._add_user_body(employee, user)) for employee in employees]

        for employee in data:
            check_result = self._validate_check_result(results, employee)
            employee["guidUnreliable"] = check_result.guid_unreliable

        print(results)

    async def delete_employee(self, supplier_id: str, employee_guid: str, user: User):
        params = {}
        params = self._add_parameter('userUuid', user.UUID, params)
        params = self._add_parameter('userLogin', user.login, params)
        url = f'{LKP_1C_URL}outsourcing/employees/{employee_guid}'
        content = await self._client1C.delete(url, params=params)
        self._validate(content)
        return True

    async def get_pretensions(self, supplier_id: str, date_from=None, date_to=None, stores: str = None,
                              pretension_guid: str = None):
        params = {}
        params = self._add_parameter('dateFrom', date_from, params)
        params = self._add_parameter('dateTo', date_to, params)
        params = self._add_parameter('stores', stores, params)
        params = self._add_parameter('pretensionGuid', pretension_guid, params)
        url = f'{LKP_1C_URL}outsourcing/pretensions/{supplier_id}/'
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')

    async def get_pretension_info(self, pretension_id: str):
        url = f'{LKP_1C_URL}outsourcing/pretensions/{pretension_id}/info'
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def add_pretension(self, supplier_id: str, body: OutsourcingAddPretensionBody, user: User):
        url = f'{LKP_1C_URL}outsourcing/pretensions/{supplier_id}/'
        content = await self._client1C.post(url, keys_to_camelcase(self._add_user_body(body, user)))
        self._validate(content)
        return content.get('data')

    async def send_to_approve_pretension(self, pretension_id: str, user: User):
        params = {}
        params = self._add_parameter('userUuid', user.UUID, params)
        params = self._add_parameter('userLogin', user.login, params)
        url = f"{LKP_1C_URL}outsourcing/pretension/{pretension_id}/sendToApprove"
        content = await self._client1C.put(url, params=params)
        self._validate(content)

    async def get_employees_work_time(self, supplier_id: str, date_from=None, date_to=None, store: str = None,
                                      pretension_guid: str = None):
        params = {}
        params = self._add_parameter('dateFrom', date_from, params)
        params = self._add_parameter('dateTo', date_to, params)
        params = self._add_parameter('store', store, params)
        params = self._add_parameter('pretensionGuid', pretension_guid, params)
        url = f'{LKP_1C_URL}outsourcing/employees/workTime/{supplier_id}/'
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')

    async def get_pretension_attachments(self, application_id, file_id=None):
        params = {}
        params = self._add_parameter('fileId', file_id, params)
        url = f'{LKP_1C_URL}outsourcing/pretension/{application_id}/attachments'
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')

    async def post_pretension_attachment(self, application_id, body):
        url = f"{LKP_1C_URL}outsourcing/pretension/{application_id}/attachments"
        content = await self._client1C.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        return content.get('data')

    async def del_pretension_attachment(self, application_id, file_id, user: User):
        url = f"{LKP_1C_URL}outsourcing/pretension/{application_id}/attachments"
        params = {}
        params = self._add_parameter('fileId', file_id, params)
        params = self._add_parameter('userUuid', user.UUID, params)
        params = self._add_parameter('userLogin', user.login, params)
        content = await self._client1C.delete(url, params=params)
        self._validate(content)

    async def get_outsourcing_statistic(self, supplier_id=None):
        url = f"{LKP_1C_URL}outsourcing/statistic/{supplier_id}"
        content = await self._client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get('data')

    async def _add_employee_to_1c(self, supplier_id: str, employees_data):
        url = f'{LKP_1C_URL}outsourcing/employees/{supplier_id}/'
        content = await self._client1C.post(url, employees_data)
        self._validate(content)

        return content.get('data')

    async def _unreliable_employee_status_data(self, guid: str):
        content = await self._client_unreliable.post('stafinfo', {'uuid': guid})
        self._validate(content)

        return content

    async def _unreliable_employee_statuses_data(self, guids: Iterable[str]) -> List[Dict]:
        body = {
            'data': [{
                'uuid': guid
            } for guid in guids if guid]
        }
        content = await self._client_unreliable.post('stafinfolist', body)
        self._validate(content)

        return content.get('data')

    async def _unreliable_employee_status(self, employee: OutsourcingEmployeeData) -> OutsourcingEmployeeStatusData:
        status_data = await self._unreliable_employee_status_data(employee.guid_unreliable)
        status = self._get_employee_status(status_data)
        rejection_reason = status_data.get('ПричинаОтказа') if status_data else ''

        return OutsourcingEmployeeStatusData(
            guid_unreliable=employee.guid_unreliable,
            employee=employee.employee,
            status=status,
            rejection_reason=rejection_reason
        )

    async def _unreliable_employee_statuses(self, employees: Iterable[OutsourcingEmployeeData]) \
            -> Dict[str, OutsourcingEmployeeStatusData]:
        guids = [employee.guid_unreliable for employee in employees]
        statuses_data = await self._unreliable_employee_statuses_data(guids)
        statuses = {}

        for employee in employees:
            status_data = list(filter(lambda x: x.get('uuid') == employee.guid_unreliable, statuses_data))
            status = self._get_employee_status(status_data[0] if status_data else None)
            rejection_reason = status_data[0].get('ПричинаОтказа') if status_data else ''

            statuses[employee.employee_guid] = OutsourcingEmployeeStatusData(
                guid_unreliable=employee.guid_unreliable,
                employee=employee.employee,
                status=status,
                rejection_reason=rejection_reason
            )
        return statuses

    async def employee_unreliable_status(self, supplier_id, employee_guid):
        employees_data = await self._get_employees(
            supplier_id=supplier_id,
            employee_guid=employee_guid)

        return await self._unreliable_employee_status(employees_data[0])

    async def employee_unreliable_statuses_by_guids(self, supplier_id, employee_guids) \
            -> Dict[str, OutsourcingEmployeeStatusData]:
        employees = await self._get_employees(
            supplier_id=supplier_id,
            employee_guid=','.join(employee_guids))

        return await self._unreliable_employee_statuses(employees)

    async def employee_unreliable_statuses_by_employees(self, employees) \
            -> Dict[str, OutsourcingEmployeeStatusData]:
        return await self._unreliable_employee_statuses(employees)

    async def run_check_unreliable(self, user: User, employee: OutsourcingEmployee) -> OutsourcingEmployeeStatusData:
        data = add_employee_to_unreliable_employee(employee, user.email)
        content = await self._client_unreliable.post('addinfo', data.model_dump())
        self._validate(content)

        status = self._get_employee_status(content)
        rejection_reason = content.get('ПричинаОтказа')

        return OutsourcingEmployeeStatusData(
            id=OutsourcingEmployee.get_id(employee.passport_series, employee.passport_number),
            guid_unreliable=content.get('uuid'),
            employee=f'{employee.firstname} {employee.surname} {employee.patronymic}',
            status=status,
            rejection_reason=rejection_reason
        )

    @staticmethod
    def _get_employee_status(unreliable_res=None):
        if not unreliable_res:
            return OutsourcingEmployeeStatus.UNKNOWN

        status = unreliable_res.get('Статус') or unreliable_res.get('status')
        # error = unreliable_res.get('Ошибка')

        if status:
            match status:
                case 'Отказ':
                    return OutsourcingEmployeeStatus.REJECTION
                case 'Одобрен':
                    return OutsourcingEmployeeStatus.VERIFICATION_PASSED
                case 'Критический':
                    return OutsourcingEmployeeStatus.VERIFICATION_PASSED
                case 'Ожидает проверки':
                    return OutsourcingEmployeeStatus.WAITING_CHECKING
                case _:
                    return OutsourcingEmployeeStatus.UNKNOWN
        else:
            return OutsourcingEmployeeStatus.UNKNOWN

    async def _get_employees(self, supplier_id, stores=None, employee_guid=None) -> List[OutsourcingEmployeeData]:
        params = self._add_parameter('stores', stores, {})
        params = self._add_parameter('employeesGuid', employee_guid, params)
        url = f'{LKP_1C_URL}outsourcing/employees/{supplier_id}/'
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)

        return [OutsourcingEmployeeData.model_validate(data) for data in content.get('data')]

    async def _get_cities(self, code: str) -> Dict[str, str]:
        if self._cities:
            return self._cities

        stores = await self._comm_service.get_available_stores(code)
        self._cities = dict([(store.get('city').get('value'), store.get('city').get('id')) for store in stores])

        return self._cities

    @staticmethod
    def _validate_check_result(results, employee):
        check_result = list(filter(
            lambda d:
            d.id == OutsourcingEmployee.get_id(employee['passportSeries'], employee['passportNumber']),
            results))
        if not results:
            raise OutsourcingErrorCheckBNSException(f'Не удалось отправить на проверку {employee["name"]}')
        if len(results) > 1:
            raise OutsourcingManyPassportException(f'{employee["passportSeries"]}  {employee["passportNumber"]}')

        return check_result[0]
