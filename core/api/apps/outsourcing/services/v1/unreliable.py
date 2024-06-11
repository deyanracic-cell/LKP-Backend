import dataclasses
import json
from typing import Dict, List, Iterable

from core.api.apps.auth.models import User
from core.api.apps.outsourcing.exceptions import OutsourcingException
from core.api.apps.outsourcing.mappers import add_employee_to_unreliable_employee
from core.api.apps.outsourcing.schemas.body import OutsourcingEmployee
from core.api.apps.outsourcing.schemas.data import OutsourcingEmployeeData, OutsourcingEmployeeStatusData, \
    OutsourcingEmployeeStatus
from core.api.apps.outsourcing.services.v1.services import OutsourcingUnreliableService
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


@dataclasses.dataclass
class OutsourcingUnreliableServiceImpl(OutsourcingUnreliableService):
    _client_unreliable: AbstractClient1c

    async def unreliable_employee_status(self, employee: OutsourcingEmployeeData) -> OutsourcingEmployeeStatusData:
        status_data = await self._unreliable_employee_status_data(employee.guid_unreliable)
        status = self._get_employee_status(status_data)
        rejection_reason = status_data.get('ПричинаОтказа') if status_data else ''

        return OutsourcingEmployeeStatusData(
            guid_unreliable=employee.guid_unreliable,
            employee=employee.employee,
            status=status,
            rejection_reason=rejection_reason
        )

    async def unreliable_employee_statuses(self, employees: Iterable[OutsourcingEmployeeData]) \
            -> Dict[str, OutsourcingEmployeeStatusData]:
        guids = [employee.guid_unreliable for employee in employees]
        statuses_data = await self._unreliable_employee_statuses_data(guids)
        statuses = {}

        for employee in employees:
            status_data = list(filter(lambda x: x.get('uuid') == employee.guid_unreliable, statuses_data))
            status = self._get_employee_status(status_data[0] if status_data else None)
            rejection_reason = status_data[0].get('ПричинаОтказа') if status_data else ''

            statuses[employee.employee_guid] = OutsourcingEmployeeStatusData(
                id=OutsourcingEmployee.get_id(employee.passport_series, employee.passport_number),
                guid_unreliable=employee.guid_unreliable,
                employee=employee.employee,
                status=status,
                rejection_reason=rejection_reason
            )
        return statuses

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

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, (Dict, List)) and content.status_code == 400:
            raise OutsourcingException(*json.loads(content.body).get('messages'))

        if isinstance(content, dict) and content.get('error'):
            raise OutsourcingException(*content.get('messages'))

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
