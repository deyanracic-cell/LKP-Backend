import dataclasses
import logging
from typing import List

import core.api.apps.outsourcing.utils as utils
from core.api.apps.auth.models import User
from core.api.apps.outsourcing.exceptions import OutsourcingBadStatusException
from core.api.apps.outsourcing.schemas.body import (
    OutsourcingApplicationAddDayBody,
    OutsourcingApplicationAddRowBody,
    OutsourcingApplicationCompleteBody,
    OutsourcingApplicationsFilter,
    OutsourcingApplicationsOrder,
)
from core.api.apps.outsourcing.schemas.data import (
    OutsourcingApplicationsData,
    OutsourcingApplicationsWithPagesData,
    OutsourcingEmployeeStatus,
    OutsourcingEmployeesWorkTypeData,
    OutsourcingPagesInfo,
)
from core.api.apps.outsourcing.services.v1.services import OutsourcingEmployeeService, OutsourcingService
from core.api.apps.outsourcing.utils import add_parameter
from core.srv.config import LKP_1C_URL
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult

logger = logging.getLogger(__name__)


@dataclasses.dataclass
class OutsourcingServiceImpl(OutsourcingService):
    _client1C: AbstractClient1c
    _employee_service: OutsourcingEmployeeService

    async def get_applications(
        self,
        supplier_id,
        date_from=None,
        date_to=None,
        stores=None,
        type_work=None,
        direction=None,
        guid_string_task=None,
        start: int | None = None,
        size: int | None = None,
    ):
        params = {}
        # raise OutsourcingException('tes/t')
        # raise Exception(f'при получении данных произошла ошибка')
        params = add_parameter("dateFrom", date_from, params)
        params = add_parameter("dateTo", date_to, params)
        params = add_parameter("stores", stores, params)
        params = add_parameter("typeWork", type_work, params)
        params = add_parameter("direction", direction, params)
        # params = add_parameter('guidStringTask', guid_string_task, params)
        params = add_parameter("start", start, params)
        params = add_parameter("size", size, params)
        url = f"{LKP_1C_URL}outsourcing/applications/{supplier_id}/"
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        utils.validate(content)
        data_1c = content.get("data")

        # Извлекаем pagesInfo и данные приложений
        pages_info = None
        applications = []

        for item in data_1c:
            if isinstance(item, dict):
                # Попробуем определить тип объекта по наличию ключевых полей
                if "shop" in item or "direction" in item or "typeWork" in item:
                    # Это данные заявки
                    data = OutsourcingApplicationsData.model_validate(item)
                    gender = set(str(d.gender.value) for d in data.outsourcing_application)
                    comment = set(str(d.comment) for d in data.outsourcing_application if d.comment)
                    data.gender = "; ".join(list(gender))
                    data.comment = "; ".join(list(comment))
                    applications.append(data)
                else:
                    # Это может быть информация о пагинации
                    try:
                        pages_info = OutsourcingPagesInfo.model_validate(item)
                    except Exception:
                        # Если не удалось валидировать как pagesInfo, пропускаем
                        pass
            elif isinstance(item, str) and item == "pagesInfo":
                # Строковый маркер pagesInfo - пропускаем
                continue

        return OutsourcingApplicationsWithPagesData(applications=applications, pagesInfo=pages_info)

    async def get_applications_with_filters(
        self,
        supplier_id: str,
        date_from: str,
        date_to: str,
        filters: List[OutsourcingApplicationsFilter],
        order: List[OutsourcingApplicationsOrder],
        start: int,
        size: int,
    ):
        """Получение заявок с фильтрацией и сортировкой."""
        params = {}
        params = add_parameter("dateFrom", date_from, params)
        params = add_parameter("dateTo", date_to, params)
        params = add_parameter("start", start, params)
        params = add_parameter("size", size, params)

        # Формируем тело запроса с фильтрами и сортировкой
        body_data = {
            "filter": [{"id": f.id, "value": f.value} for f in filters],
            "order": [{"id": o.id, "asc": o.asc} for o in order],
        }

        url = f"{LKP_1C_URL}outsourcing/applications/{supplier_id}/"

        logger.info("1. ========================")

        content = await self._client1C.post(url, body_data, params=params)

        logger.info("2. ========================")
        cont = content.get("data")
        logger.info(f"data from 1C: {cont}")

        utils.validate(content)
        data_1c = content.get("data")

        logger.info("data_1c = %s", data_1c)

        # Извлекаем pagesInfo и данные приложений
        pages_info = None
        applications = []

        for item in data_1c:
            if isinstance(item, dict):
                # Попробуем определить тип объекта по наличию ключевых полей
                if "shop" in item or "direction" in item or "typeWork" in item:
                    # Это данные заявки
                    data = OutsourcingApplicationsData.model_validate(item)
                    gender = set(str(d.gender.value) for d in data.outsourcing_application)
                    comment = set(str(d.comment) for d in data.outsourcing_application if d.comment)
                    data.gender = "; ".join(list(gender))
                    data.comment = "; ".join(list(comment))
                    applications.append(data)
                else:
                    # Это может быть информация о пагинации
                    try:
                        pages_info = OutsourcingPagesInfo.model_validate(item)
                    except Exception:
                        # Если не удалось валидировать как pagesInfo, пропускаем
                        pass
            elif isinstance(item, str) and item == "pagesInfo":
                # Строковый маркер pagesInfo - пропускаем
                continue

        return OutsourcingApplicationsWithPagesData(applications=applications, pagesInfo=pages_info)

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
    ):
        params = {}
        params = add_parameter("dateFrom", date_start, params)
        params = add_parameter("dateTo", date_end, params)
        params = add_parameter("gender", gender, params)
        params = add_parameter("store", store, params)
        params = add_parameter("typeWork", type_work, params)
        params = add_parameter("direction", direction, params)
        params = add_parameter("guidTask", guid_task, params)
        url = f"{LKP_1C_URL}outsourcing/application/employees/{supplier_id}/"
        content = await self._client1C.get(url, MethodResult.Data, params=params)
        utils.validate(content)
        return content.get("data")

    async def add_application_row(self, supplier_id, body: OutsourcingApplicationAddRowBody, user: User):
        employee_guids = [employee.employee for employee in body.employees]
        await self._check_employees_status(supplier_id, employee_guids)

        url = f"{LKP_1C_URL}outsourcing/applications/{supplier_id}/"
        content = await self._client1C.post(url, keys_to_camelcase(utils.add_user_body(body, user)))
        utils.validate(content)
        return True

    async def add_application_day(self, supplier_id, body: OutsourcingApplicationAddDayBody, user: User):
        employee_guids = [
            employee.employee
            for employee in body.employees
            if employee.employee != "00000000-0000-0000-0000-000000000000"
        ]

        if employee_guids:
            await self._check_employees_status(supplier_id, employee_guids)

        url = f"{LKP_1C_URL}outsourcing/applications/day/{supplier_id}/"
        content = await self._client1C.post(url, keys_to_camelcase(utils.add_user_body(body, user)))
        utils.validate(content)

        return True

    async def get_outsourcing_statistic(self, supplier_id=None):
        url = f"{LKP_1C_URL}outsourcing/statistic/{supplier_id}"
        content = await self._client1C.get(url, MethodResult.Data)
        utils.validate(content)
        return content.get("data")

    async def get_employees_work_type(self):
        url = f"{LKP_1C_URL}outsourcing/worktype"
        content = await self._client1C.get(url, MethodResult.Data)
        utils.validate(content)

        return [OutsourcingEmployeesWorkTypeData.model_validate(item) for item in content.get("data")]

    async def _check_employees_status(self, supplier_id: str, employee_guids: List[str]) -> None:
        statuses = await self._employee_service.employee_unreliable_statuses_by_guids(supplier_id, employee_guids)

        errors = []
        for result in statuses:
            if statuses[result].status != OutsourcingEmployeeStatus.VERIFICATION_PASSED:
                errors.append(f"{statuses[result].employee}: {statuses[result].status.value.value}")

        if errors:
            raise OutsourcingBadStatusException(".  \n".join(errors))

    async def add_application_complete(self, supplier_id: str, body: OutsourcingApplicationCompleteBody, user: User):
        url = f"{LKP_1C_URL}outsourcing/status/{supplier_id}/"
        content = await self._client1C.post(url, keys_to_camelcase(utils.add_user_body(body, user)))
        utils.validate(content)

        return content.get("data")[0].get("status")
