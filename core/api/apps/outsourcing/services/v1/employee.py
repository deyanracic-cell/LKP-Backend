import asyncio
import dataclasses
import hashlib
import uuid
from collections import defaultdict
from typing import Dict, List, Optional

from pydantic import ValidationError

import core.api.apps.outsourcing.utils as utils
from core.api.apps.auth.models import User
from core.api.apps.comm.service_v1 import CommService
from core.api.apps.outsourcing.exceptions import (
    OutsourcingErrorCheckBNSException,
    OutsourcingExcelValidateException,
    OutsourcingManyPassportException,
    OutsourcingNotValidExcelException,
)
from core.api.apps.outsourcing.mappers import upload_data_to_employee
from core.api.apps.outsourcing.schemas.body import OutsourcingEmployee
from core.api.apps.outsourcing.schemas.data import (
    OutsourcingEmployeeData,
    OutsourcingEmployeeExcelData,
    OutsourcingEmployeeStatus,
    OutsourcingEmployeeStatusData,
    OutsourcingEmployeeUnreliableData,
)
from core.api.apps.outsourcing.services.v1.services import OutsourcingEmployeeService, OutsourcingUnreliableService
from core.api.apps.outsourcing.utils import add_parameter
from core.srv.config import LKP_1C_URL
from core.srv.func.customer_helpers import get_current_customer_code
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult
from core.srv.services.excel.exceptions import UploadExcelException
from core.srv.services.excel.services import ExcelReaderService


@dataclasses.dataclass
class OutsourcingEmployeeServiceImpl(OutsourcingEmployeeService):
    _client1C: AbstractClient1c
    _unreliable_service: OutsourcingUnreliableService
    _client_excel: ExcelReaderService
    _comm_service: CommService
    _cities: Optional[Dict[str, str]]

    async def get_employees(
        self, supplier_id, stores=None, employee_guid=None, return_files=True
    ) -> List[OutsourcingEmployeeData]:
        employees = await self._get_employees(supplier_id, stores, employee_guid, return_files)
        try:
            statuses = await self.employee_unreliable_statuses_by_employees(employees)
            self._fill_status_in_employees(employees, statuses)
        except Exception as e:
            print(e.args)

        return employees

    async def add_employee(self, supplier_id, employee: OutsourcingEmployee, user: User):
        data: Dict = keys_to_camelcase(utils.add_user_body(employee, user))
        employees_1c = await self._add_employee_to_1c(supplier_id, data)

        unreliable_data = await self._check_employee(OutsourcingEmployeeUnreliableData.model_validate(data))
        employee.check_id = unreliable_data.check_id if unreliable_data.check_id else str(uuid.uuid4())

        check_result = await self._unreliable_service.run_check_unreliable(user, employee)
        employee.guid_unreliable = check_result.guid_unreliable

        data: Dict = keys_to_camelcase(utils.add_user_body(employee, user))
        employees_1c = await self._update_employee_in_1c(employees_1c[0]["employeeGuid"], data)

        for employee in employees_1c:
            employee["status"] = check_result.status.value.value
            employee["statusName"] = check_result.status.value.id

        return employees_1c

    async def load_employees_template(self) -> str:
        return ""

    async def add_employees_excel(self, supplier_id, data, user: User):
        try:
            employees_data = await self._client_excel.read_base64(
                data, OutsourcingEmployeeExcelData, sheet="employees", load_images=True
            )
        except ValidationError as ve:
            errors = ve.errors()
            error_messages = []

            for err in errors:
                loc = ".".join(str(loc_part) for loc_part in err.get("loc", []))
                field_name = OutsourcingEmployeeExcelData.field_translations.get(loc, loc)
                msg = err.get("msg", "")

                if "Неверная дата:" in msg:
                    error_value = msg.split("Неверная дата:")[-1].strip()
                    formatted_msg = f"• {field_name}: Неверная дата - {error_value}"
                elif "Input should be a valid date or datetime" in msg:
                    formatted_msg = f"• {field_name}: Некорректный формат даты"
                elif "Field required" in msg:
                    formatted_msg = f"• {field_name}: Обязательное поле не заполнено"
                elif "should be a valid string" in msg:
                    formatted_msg = f"• {field_name}: Некорректное значение"
                else:
                    formatted_msg = f"• {field_name}: {msg}"

                error_messages.append(formatted_msg)

            error_text = "Обнаружены ошибки в данных:\n" + "\n".join(error_messages)
            raise OutsourcingExcelValidateException(error_text)
        except UploadExcelException as ue:
            raise OutsourcingExcelValidateException(f"Ошибка загрузки Excel: {ue}")

        current_supplier_code = await get_current_customer_code(user)
        if not current_supplier_code:
            raise OutsourcingExcelValidateException("У пользователя не установлен текущий контрагент")

        cities = await self._get_cities(current_supplier_code)

        employees: List[OutsourcingEmployee] = [
            self._get_upload_data_to_employee(self._prepare_employee(d), cities) for d in employees_data
        ]
        self._validate_duplicate_employees(employees)
        data = []
        for employee in employees:
            self._employee_inn_validation(employee.inn)
            self._employee_phone_validation(employee.phone)
            item = keys_to_camelcase(utils.add_user_body(employee, user))
            data.append(item)

        employees_1c = await self._add_employees_to_1c(supplier_id, data)

        tasks = [self._check_employee(OutsourcingEmployeeUnreliableData.model_validate(data)) for data in employees_1c]
        check_results = await asyncio.gather(*tasks)

        for employee in check_results:
            t: List[OutsourcingEmployee] = list(filter(lambda item: item.inn == employee.inn, employees))
            if t:
                t[0].check_id = employee.check_id if employee.check_id else str(uuid.uuid4())
            else:
                raise OutsourcingNotValidExcelException(
                    f"Полученный из 1с инн не совпадает не с одним введенным инн\n" f"Получен из 1с: {employee.inn}\n"
                )

        tasks = [self._unreliable_service.run_check_unreliable(user, employee) for employee in employees]
        check_results = await asyncio.gather(*tasks)

        for employee in employees_1c:
            check_result = self._validate_check_result(check_results, employee)
            employee["guidUnreliable"] = check_result.guid_unreliable
            employee["status"] = check_result.status.value.value
            t: List[OutsourcingEmployee] = list(filter(lambda item: item.inn == employee["inn"], employees))
            t[0].guid_unreliable = employee["guidUnreliable"]
            # t[0].check_id = employee["checkID"] if employee["checkID"] else str(uuid.uuid4())

        data = [keys_to_camelcase(utils.add_user_body(employee, user)) for employee in employees]

        tasks = [
            self._update_employee_in_1c(self._get_employee_guid_by_inn(employee_1c, employees_1c), employee_1c)
            for employee_1c in data
        ]
        await asyncio.gather(*tasks)

        return employees_1c

    async def delete_employee(self, supplier_id: str, employee_guid: str, user: User):
        params = add_parameter("userUuid", user.UUID, {})
        params = add_parameter("userLogin", user.login, params)
        url = f"{LKP_1C_URL}outsourcing/employees/{employee_guid}"
        content = await self._client1C.delete(url, params=params)
        utils.validate(content)
        return True

    async def get_employees_work_time(
        self, supplier_id: str, date_from=None, date_to=None, store: str = None, pretension_guid: str = None
    ):
        params = {}
        params = add_parameter("dateFrom", date_from, params)
        params = add_parameter("dateTo", date_to, params)
        params = add_parameter("store", store, params)
        params = add_parameter("pretensionGuid", pretension_guid, params)
        url = f"{LKP_1C_URL}outsourcing/employees/workTime/{supplier_id}/"
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        utils.validate(content)
        return content.get("data")

    async def update_employee(self, employee_guid: str, employee: OutsourcingEmployee, user: User):
        data: Dict = keys_to_camelcase(utils.add_user_body(employee, user))
        employees_1c = await self._update_employee_in_1c(employee_guid, data)
        employees: OutsourcingEmployeeData = self.create_outsourcing_employee_data(employee)

        if employee.file_data:
            await self._unreliable_service.unreliable_employee_update_photo(
                employee.file_data, employee.guid_unreliable
            )

        if employee.edit_more_columns:
            delattr(employee, "edit_more_columns")
            check_result = await self._unreliable_service.run_check_unreliable(user, employee)
            for employee in employees_1c:
                employee["status"] = check_result.status.value.value
        else:
            get_status = await self._unreliable_service.unreliable_employee_status(employees)
            status = get_status.status.value
            employees_1c[0]["statusName"] = status.id
            employees_1c[0]["status"] = status.value

        return employees_1c

    @staticmethod
    def create_outsourcing_employee_data(employee: OutsourcingEmployee) -> OutsourcingEmployeeData:
        return OutsourcingEmployeeData(
            inn=employee.inn,
            employee=employee.name,
            firstname=employee.firstname,
            surname=employee.surname,
            patronymic=employee.patronymic,
            birthdate=employee.birthdate,
            address=employee.address,
            passportSeries=employee.passport_series,
            passportNumber=employee.passport_number,
            phone=employee.phone,
            city=employee.city,
            cityGuid=employee.city,
            guidUnreliable=employee.guid_unreliable,
            passportIssueDate=employee.passport_issue_date,
            checkID=employee.check_id,
            employeeGuid=employee.employee_guid,
            date=employee.date,
            documentType=employee.document_type,
        )

    @staticmethod
    def _fill_status_in_employees(
        employees: list[OutsourcingEmployeeData], statuses: dict[str, OutsourcingEmployeeStatusData]
    ):
        for employee in employees:
            status_data = statuses[employee.employee_guid]
            employee.status = (
                status_data.status.value.value if status_data else OutsourcingEmployeeStatus.UNKNOWN.value.value
            )
            employee.status_name = status_data.status.name
            employee.reason_for_revision = status_data.reason_for_revision

    @staticmethod
    def _get_upload_data_to_employee(employee_data, cities: dict[str, str]):
        city = cities.get(employee_data.city)
        if not city:
            raise OutsourcingExcelValidateException(f"В файле указан несуществующий город: {employee_data.city}")
        return upload_data_to_employee(employee_data, city)

    async def _add_employee_to_1c(self, supplier_id: str, employees_data):
        params = add_parameter("supplier_id", supplier_id, {})
        url = f"{LKP_1C_URL}outsourcing/employees/"
        content = await self._client1C.post(url, employees_data, params)
        utils.validate(content)

        return content.get("data")

    async def _add_employees_to_1c(self, supplier_id: str, employees_data):
        params = add_parameter("supplier_id", supplier_id, {})
        url = f"{LKP_1C_URL}outsourcing/employees/add_list/{supplier_id}"
        content = await self._client1C.post(url, employees_data, params)
        utils.validate(content)

        return content.get("data")

    async def _update_employee_in_1c(self, employee_guid: str, employees_data):
        params = add_parameter("employee_guid", employee_guid, {})
        url = f"{LKP_1C_URL}outsourcing/employees/{employee_guid}"
        content = await self._client1C.patch(url, employees_data, params)
        utils.validate(content)

        return content.get("data")

    async def employee_unreliable_status(self, supplier_id, employee_guid):
        employees_data = await self._get_employees(
            supplier_id=supplier_id, employee_guid=employee_guid, return_files=False
        )

        return await self._unreliable_service.unreliable_employee_status(employees_data[0])

    async def employee_unreliable_statuses_by_guids(
        self, supplier_id, employee_guids
    ) -> Dict[str, OutsourcingEmployeeStatusData]:
        employees = await self._get_employees(
            supplier_id=supplier_id, employee_guid=",".join(employee_guids), return_files=False
        )

        return await self._unreliable_service.unreliable_employee_statuses(employees)

    async def employee_unreliable_statuses_by_employees(self, employees) -> Dict[str, OutsourcingEmployeeStatusData]:
        return await self._unreliable_service.unreliable_employee_statuses(employees)

    async def _get_employees(
        self, supplier_id, stores=None, employee_guid=None, return_files: bool = False
    ) -> List[OutsourcingEmployeeData]:
        params = add_parameter("supplier_id", supplier_id, {})
        params = add_parameter("stores", stores, params)
        params = add_parameter("employeesGuid", employee_guid, params)
        params = add_parameter("returnFiles", int(return_files), params)
        url = f"{LKP_1C_URL}outsourcing/employees/"
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        utils.validate(content)

        return [OutsourcingEmployeeData.model_validate(data) for data in content.get("data")]

    @staticmethod
    def _validate_check_result(results, employee):
        check_result = list(
            filter(
                lambda d: d.id == OutsourcingEmployee.get_id(employee["passportSeries"], employee["passportNumber"]),
                results,
            )
        )
        if not check_result:
            raise OutsourcingErrorCheckBNSException(
                f"Не удалось отправить на проверку" f' {employee.get("name") or employee.get("employee")}'
            )
        if len(check_result) > 1:
            raise OutsourcingManyPassportException(f'{employee["passportSeries"]}  {employee["passportNumber"]}')

        return check_result[0]

    async def _get_cities(self, code: str) -> Dict[str, str]:
        if self._cities:
            return self._cities

        stores = await self._comm_service.get_available_stores(code)
        self._cities = dict([(store.get("city").get("value"), store.get("city").get("id")) for store in stores])

        return self._cities

    @staticmethod
    def _get_employee_guid_by_inn(employee: Dict, data: List[Dict]) -> str:
        result: List[Dict] = list(filter(lambda item: item["inn"] == employee["inn"], data))
        return result[0]["employeeGuid"]

    async def _check_employee(
        self, employee_data: OutsourcingEmployeeUnreliableData
    ) -> OutsourcingEmployeeUnreliableData:

        params = add_parameter("passportSeries", employee_data.passport_series, {})
        params = add_parameter("passportNumber", employee_data.passport_number, params)
        params = add_parameter("inn", employee_data.inn, params)
        params = add_parameter("guidUnreliable", employee_data.guid_unreliable, params)
        params = add_parameter("checkID", employee_data.check_id, params)

        url = f"{LKP_1C_URL}outsourcing/employees/check"
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        utils.validate(content)
        return OutsourcingEmployeeUnreliableData.model_validate(content.get("data"))

    @staticmethod
    def _employee_inn_validation(inn):
        """
        Валидатор ИНН (10 или 12 цифр) с проверкой контрольных цифр по алгоритму ФНС.

        :param value: строка с ИНН для проверки
        :raises OutsourcingNotValidExcelException: при ошибках валидации
        """

        if not inn.isdigit():
            raise OutsourcingNotValidExcelException(f"ИНН может состоять только из цифр. Неверный ИНН: {inn}")

        def check_digit(inn: str, coefficients: list[int]) -> int:
            s = sum(coef * int(digit) for coef, digit in zip(coefficients, inn))
            return (s % 11) % 10

        length = len(inn)
        if length == 10:
            n10 = check_digit(inn, [2, 4, 10, 3, 5, 9, 4, 6, 8])
            if n10 != int(inn[9]):
                raise OutsourcingNotValidExcelException(f"Неправильное контрольное число. Неверный ИНН: {inn}")
        elif length == 12:
            n11 = check_digit(inn, [7, 2, 4, 10, 3, 5, 9, 4, 6, 8])
            n12 = check_digit(inn, [3, 7, 2, 4, 10, 3, 5, 9, 4, 6, 8])
            if n11 != int(inn[10]) or n12 != int(inn[11]):
                raise OutsourcingNotValidExcelException(f"Неправильное контрольное число. Неверный ИНН: {inn}")
        else:
            raise OutsourcingNotValidExcelException(
                f"ИНН может состоять только из 10 (юр. лицо) " f"или 12 (физ. лицо) цифр. Неверный ИНН: {inn}"
            )

    @staticmethod
    def _employee_phone_validation(phone):
        if len(phone) != 11:
            raise OutsourcingNotValidExcelException(
                f"Номер может состоять только из 11 символов. Неверный номер: {phone}"
            )

        if not phone.isdigit():
            raise OutsourcingNotValidExcelException(f"Номер может состоять только из цифр. Неверный номер: {phone}")

        if phone[0] != "7":
            raise OutsourcingNotValidExcelException(
                f"Номер телефона должен начинаться с цифры 7. Неверный номер: {phone}"
            )

    def _prepare_employee(self, employee: OutsourcingEmployeeExcelData):
        employee.clean_spaces()
        return employee

    def _hash_data(self, data: str) -> str:
        """Вычислить SHA256 хеш строки."""
        return hashlib.sha256(data.encode("utf-8")).hexdigest()

    def _validate_duplicate_employees(self, employees: List[OutsourcingEmployee]) -> None:
        """
        Проверяет дублирование сотрудников по:
         1) ИНН
         2) Паспорт (серия + номер)
         3) ФИО + ИНН
         4) Фото (file_data)
        """

        duplicates = defaultdict(list)

        employee_data = [
            {
                "inn": emp.inn.strip() if emp.inn else None,
                "passport": (
                    emp.passport_series.strip().upper() if emp.passport_series else None,
                    emp.passport_number.strip() if emp.passport_number else None,
                ),
                "fio": (
                    emp.surname.strip().lower() if emp.surname else "",
                    emp.firstname.strip().lower() if emp.firstname else "",
                    emp.patronymic.strip().lower() if emp.patronymic else "",
                ),
                "photo_hash": self._hash_data(emp.file_data) if emp.file_data else None,
                "index": idx,
            }
            for idx, emp in enumerate(employees)
        ]

        keys = {
            "ИНН": defaultdict(list),
            "Паспорт (серия + номер)": defaultdict(list),
            "ФИО + ИНН": defaultdict(list),
            "Фото": defaultdict(list),
        }

        for data in employee_data:
            inn, passport, fio, photo_hash, idx = (
                data["inn"],
                data["passport"],
                data["fio"],
                data["photo_hash"],
                data["index"],
            )

            if inn:
                keys["ИНН"][inn].append(idx)
            if passport[0] and passport[1]:
                keys["Паспорт (серия + номер)"][passport].append(idx)
            if inn and any(fio):
                keys["ФИО + ИНН"][(fio, inn)].append(idx)
            if photo_hash:
                keys["Фото"][photo_hash].append(idx)

        def add_duplicates(check_name, mapping):
            for key, indices in mapping.items():
                if len(indices) > 1:
                    duplicates[check_name].append([employees[i] for i in indices])

        for check in keys.keys():
            add_duplicates(check, keys[check])

        if duplicates:
            messages = [
                f"Дубликаты по {check}: "
                + ", ".join(f"{emp.surname} {emp.firstname} {emp.patronymic} (ИНН: {emp.inn})" for emp in group)
                for check, groups in duplicates.items()
                for group in groups
            ]
            error_message = "\n".join(messages)
            raise OutsourcingExcelValidateException(f"Найдены дубликаты сотрудников:\n{error_message}")
