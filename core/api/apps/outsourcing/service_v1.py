import abc
import asyncio
import dataclasses
import datetime
import json
from typing import List

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.exceptions import OutsourcingException, OutsourcingBadStatusException
from core.api.apps.outsourcing.mappers import add_employee_to_unreliable_employee
from core.api.apps.outsourcing.schemas.body import OutsourcingAddEmployeeBody, OutsourcingAddExcelEmployeeBody, \
    OutsourcingAddPretensionBody, OutsourcingAttachmentsAdd, OutsourcingApplicationAddRowBody, \
    OutsourcingApplicationAddDayBody, OutsourcingUnreliableEmployeeBody
from core.api.apps.outsourcing.schemas.data import OutsourcingApplicationsData, OutsourcingEmployeeData, \
    OutsourcingEmployeesWorkTimeData, ApplicationAttachmentsListData, OutsourcingPretensionData, \
    OutsourcingPretensionInfoData, OutsourcingStatisticData, OutsourcingApplicationDayEmployeeData, \
    OutsourcingStatusEmployeeData, OutsourcingEmployeeStatus
from core.srv.config import LKP_1C_URL
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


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
    async def add_employee(self, supplier_id: str, body: OutsourcingAddEmployeeBody, user: User) -> \
            List[OutsourcingEmployeeData]:
        """Метод для добавления сотрудников аутсорс"""

    @abc.abstractmethod
    async def add_employee_excel(self, supplier_id: str, body: OutsourcingAddExcelEmployeeBody, user: User) -> \
            List[str]:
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
    async def status_unreliable_employee(self, firstname: str, surname: str, patronymic: str,
                                         birthdate: datetime.datetime,
                                         series: str, number: str) -> OutsourcingStatusEmployeeData:
        """Метод для получения статуса сотрудника в базе неблагонадежных сотрудников"""

    async def run_check_unreliable(self, user: User, data: OutsourcingUnreliableEmployeeBody) \
            -> OutsourcingStatusEmployeeData:
        """Метод для запуска проверки сотрудника в базе неблагонадежных сотрудников"""


@dataclasses.dataclass
class OutsourcingService(AbstractOutsourcing):
    _client1C: AbstractClient1c
    _client_unreliable: AbstractClient1c

    @staticmethod
    def _add_parameter(name: str, value, params):
        if value and value != 'None' and value != 'undefined':
            params[name] = value
        return params

    @staticmethod
    def _add_user_body(body, user: User):
        return {**body.dict(), **{
            "user_uuid": user.UUID,
            "user_login": user.login
        }}

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code == 400:
            raise OutsourcingException(*json.loads(content.body).get('messages'))

        if content.get('error'):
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
        params = self._add_parameter('guidStringTask', guid_string_task, params)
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
        employees_data = await self._get_employees(
            supplier_id=supplier_id,
            employee_guid=','.join(employee_guids))

        tasks = []
        errors = []
        for employee_data in employees_data:
            employee = OutsourcingEmployeeData.parse_obj(employee_data)
            tasks.append(self.status_unreliable_employee(employee.firstname, employee.surname, employee.patronymic,
                                                         datetime.datetime(employee.birthdate.year,
                                                                           employee.birthdate.month,
                                                                           employee.birthdate.day),
                                                         employee.passport_series, employee.passport_number))
        results: tuple[OutsourcingStatusEmployeeData] = await asyncio.gather(*tasks)

        for result in results:
            if result.status != OutsourcingEmployeeStatus.VERIFICATION_PASSED:
                errors.append(f'{result.employee}: {result.status.value.value}')

        if errors:
            raise OutsourcingBadStatusException('.  \n'.join(errors))

        url = f'{LKP_1C_URL}outsourcing/applications/day/{supplier_id}/'
        content = await self._client1C.post(url, keys_to_camelcase(self._add_user_body(body, user)))
        self._validate(content)

        return True

    async def get_employees(self, supplier_id, stores=None, employee_guid=None):
        return await self._get_employees(supplier_id, stores, employee_guid)

    async def add_employee(self, supplier_id, body: OutsourcingAddEmployeeBody, user: User):
        url = f'{LKP_1C_URL}outsourcing/employees/{supplier_id}/'
        content = await self._client1C.post(url, keys_to_camelcase(self._add_user_body(body, user)))
        self._validate(content)

        await self.run_check_unreliable(
            user,
            add_employee_to_unreliable_employee(body))

        return content.get('data')

    async def add_employee_excel(self, supplier_id, body: OutsourcingAddExcelEmployeeBody, user: User):
        url = f'{LKP_1C_URL}outsourcing/employees/excel/{supplier_id}/'
        content = await self._client1C.post(url, keys_to_camelcase(self._add_user_body(body, user)))
        self._validate(content)
        return content.get('data')

    async def delete_employee(self, supplier_id: str, employee_guid: str, user: User):
        params = {}
        params = self._add_parameter('userUuid', user.UUID, params)
        params = self._add_parameter('userLogin', user.login, params)
        url = f'{LKP_1C_URL}outsourcing/employees/{supplier_id}/{employee_guid}'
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

    async def _status_unreliable_employee(self, firstname: str, surname: str, patronymic: str,
                                          birthdate: datetime.datetime,
                                          series: str, number: str):
        body = {
            'firstname': firstname,
            'surname': surname,
            'patronymic': patronymic,
            'birthdate': datetime.datetime.isoformat(birthdate),
            'series': series,
            'number': number,
            'email': '',
            'regAddress': '',
            'fileData': ''
        }

        content = await self._client_unreliable.post('stafinfo', body)
        self._validate(content)

        return content

    async def status_unreliable_employee(self, firstname, surname, patronymic, birthdate, series, number):

        if series and number:
            content = await self._status_unreliable_employee(firstname, surname, patronymic, birthdate, series, number)

            status = self._get_employee_status(content)
            rejection_reason = content.get('ПричинаОтказа')
        else:
            status = self._get_employee_status()
            rejection_reason = ''

        return OutsourcingStatusEmployeeData(
            employee=f'{surname} {firstname} {patronymic}',
            status=status,
            rejection_reason=rejection_reason
        )

    async def run_check_unreliable(self, user, data):
        body = {
            'firstname': data.firstname,
            'surname': data.surname,
            'patronymic': data.patronymic,
            'birthdate': datetime.datetime.isoformat(data.birthdate),
            'series': data.passport_series,
            'number': data.passport_number,
            'email': user.email,
            'regAddress': data.address,
            'fileData': data.file_data
        }

        content = await self._client_unreliable.post('addinfo', body)
        if isinstance(content, dict) and not content:
            content = await self._status_unreliable_employee(
                data.firstname,
                data.surname,
                data.patronymic,
                data.birthdate,
                data.passport_series,
                data.passport_number
            )
        self._validate(content)

        status = self._get_employee_status(content)
        rejection_reason = content.get('ПричинаОтказа')

        return OutsourcingStatusEmployeeData(
            employee=f'{data.surname} {data.firstname} {data.patronymic}',
            status=status,
            rejection_reason=rejection_reason
        )

    @staticmethod
    def _get_employee_status(unreliable_res=None):
        if not unreliable_res:
            return OutsourcingEmployeeStatus.UNKNOWN

        status = unreliable_res.get('Статус')
        error = unreliable_res.get('Ошибка')

        if status:
            match status:
                case 'Отказ':
                    return OutsourcingEmployeeStatus.REJECTION
                case 'Одобрен':
                    return OutsourcingEmployeeStatus.VERIFICATION_PASSED
                case 'Ожидает проверки':
                    return OutsourcingEmployeeStatus.WAITING_CHECKING
                case _:
                    return OutsourcingEmployeeStatus.UNKNOWN
        elif error:
            return OutsourcingEmployeeStatus.UNKNOWN

    async def _get_employees(self, supplier_id, stores=None, employee_guid=None):
        params = {}
        params = self._add_parameter('stores', stores, params)
        params = self._add_parameter('employeesGuid', employee_guid, params)
        url = f'{LKP_1C_URL}outsourcing/employees/{supplier_id}/'
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        self._validate(content)
        return content.get('data')
