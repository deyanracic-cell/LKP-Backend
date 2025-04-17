import dataclasses
from typing import Dict, Iterable, List

from core.api.apps.auth.models import User
from core.api.apps.outsourcing import utils
from core.api.apps.outsourcing.mappers import add_employee_to_unreliable_employee
from core.api.apps.outsourcing.schemas.body import OutsourcingEmployee
from core.api.apps.outsourcing.schemas.data import (
    OutsourcingEmployeeData,
    OutsourcingEmployeeStatus,
    OutsourcingEmployeeStatusData,
)
from core.api.apps.outsourcing.services.v1.services import OutsourcingUnreliableService
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


@dataclasses.dataclass
class OutsourcingUnreliableServiceImpl(OutsourcingUnreliableService):
    _client_unreliable: AbstractClient1c

    async def unreliable_employee_status(self, employee: OutsourcingEmployeeData) -> OutsourcingEmployeeStatusData:
        status_data = await self._unreliable_employee_status_data(employee.guid_unreliable, employee.check_id)
        # status_data = {'guid': employee.guid_unreliable, 'checkID': employee.check_id}

        # Получаем статус и причины
        statuses = self.get_status_reason(status_data)

        return OutsourcingEmployeeStatusData(
            id=OutsourcingEmployee.get_id(employee.passport_series, employee.passport_number),
            guid_unreliable=employee.guid_unreliable,
            employee=employee.employee,
            status=statuses["status"],
            rejection_reason=statuses["rejection_reason"],
            reason_for_revision=statuses["reason_for_revision"],
        )

    async def unreliable_employee_statuses(
        self, employees: Iterable[OutsourcingEmployeeData]
    ) -> Dict[str, OutsourcingEmployeeStatusData]:
        data = [{"guid": employee.guid_unreliable, "checkID": employee.check_id} for employee in employees]
        statuses_data = await self._unreliable_employee_statuses_data_by_checkid(data)

        # Создаем словарь для статусов
        statuses = {
            employee.employee_guid: await self._create_status_data(employee, statuses_data) for employee in employees
        }

        return statuses

    async def _create_status_data(
        self, employee: OutsourcingEmployeeData, statuses_data
    ) -> OutsourcingEmployeeStatusData:
        # Фильтруем данные статусов по uuid
        status_data = next((x for x in statuses_data if x.get("uuid") == employee.guid_unreliable), None)

        # Получаем статус и причины
        statuses = self.get_status_reason(status_data)

        return OutsourcingEmployeeStatusData(
            id=OutsourcingEmployee.get_id(employee.passport_series, employee.passport_number),
            guid_unreliable=employee.guid_unreliable,
            employee=employee.employee,
            status=statuses["status"],
            rejection_reason=statuses["rejection_reason"],
            reason_for_revision=statuses["reason_for_revision"],
        )

    def get_status_reason(self, status_data):
        # Проверяем, есть ли данные статуса
        if not status_data:
            return {"status": OutsourcingEmployeeStatus.UNKNOWN, "rejection_reason": "", "reason_for_revision": ""}

        # Получаем статус и причины
        status = self._get_employee_status(status_data)
        rejection_reason = status_data.get("ПричинаОтказа", "")
        reason_for_revision = status_data.get("reason_for_revision", "")

        return {"status": status, "rejection_reason": rejection_reason, "reason_for_revision": reason_for_revision}

    async def run_check_unreliable(self, user: User, employee: OutsourcingEmployee) -> OutsourcingEmployeeStatusData:
        data = add_employee_to_unreliable_employee(employee, user.email)
        content = await self._client_unreliable.post("addinfo", data.model_dump())
        utils.validate(content)

        status = self._get_employee_status(content)
        rejection_reason = content.get("ПричинаОтказа")
        reason_for_revision = content.get("reason_for_revision")

        return OutsourcingEmployeeStatusData(
            id=OutsourcingEmployee.get_id(employee.passport_series, employee.passport_number),
            guid_unreliable=content.get("uuid"),
            employee=f"{employee.firstname} {employee.surname} {employee.patronymic}",
            status=status,
            rejection_reason=rejection_reason,
            reason_for_revision=reason_for_revision,
        )

    @staticmethod
    def _get_employee_status(unreliable_res=None):
        if not unreliable_res:
            return OutsourcingEmployeeStatus.UNKNOWN

        status = unreliable_res.get("Статус") or unreliable_res.get("status")
        # error = unreliable_res.get('Ошибка')

        if status:
            match str(status).lower():
                case "отказ" | "неблагонадежный":
                    return OutsourcingEmployeeStatus.REJECTION
                case "одобрен" | "критический" | "благонадежный":
                    return OutsourcingEmployeeStatus.VERIFICATION_PASSED
                case "ожидает проверки" | "ожидает проверки более 3-х дней":
                    return OutsourcingEmployeeStatus.WAITING_CHECKING
                case "отправлено на доработку":
                    return OutsourcingEmployeeStatus.REVISION
                case _:
                    return OutsourcingEmployeeStatus.UNKNOWN
        else:
            return OutsourcingEmployeeStatus.UNKNOWN

    async def _unreliable_employee_status_data(self, guid: str, checkid: str):
        content = await self._client_unreliable.post("stafinfo", {"uuid": guid, "CheckID": checkid})
        utils.validate(content)

        return content

    async def _unreliable_employee_statuses_data(self, guids: Iterable[str]) -> List[Dict]:
        body = {"data": [{"uuid": guid} for guid in guids if guid]}
        content = await self._client_unreliable.post("stafinfolist", body)
        utils.validate(content)

        return content.get("data")

    async def _unreliable_employee_statuses_data_by_checkid(self, data: List[Dict]) -> List[Dict]:
        body = {
            "data": [{"uuid": item.get("guid"), "CheckID": item.get("checkID")} for item in data if item.get("guid")]
        }
        content = await self._client_unreliable.post("stafinfolist", body)
        utils.validate(content)

        return content.get("data")

    async def unreliable_employee_update_photo(self, photo: str, guid: str):
        body = {"uuid": guid, "foto": photo}
        content = await self._client_unreliable.post("updatephoto", body)
        if content:
            utils.validate(content)

        return
