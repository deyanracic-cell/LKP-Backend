import abc
import dataclasses
import json
from typing import Any, Dict, List, Optional

from dadata import Dadata

from core.api.apps.auth.models import Service
from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.models import PartnerType
from core.api.apps.registration.schemas.body import RegistrationPartnerBody
from core.api.apps.registration.schemas.data import PartnerByInnData, PartnerTypeData, ServiceData
from core.base.models import Legitimacy
from core.srv.api.idoc_1c import Idoc1C
from core.srv.config import LKP_CORPORTAL_URL, TOKEN_DADATA
from core.srv.db.mongodb import engine
from core.srv.func.func import keys_to_camelcase
from core.srv.jobs.load_wares_groups_from_kafka import UploadWaresGroupsAppContainer
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult


@dataclasses.dataclass
class AbstractRegistration(abc.ABC):
    __client1C: AbstractClient1c
    __client_corportal: AbstractClient1c

    @abc.abstractmethod
    async def get_partner_types(self) -> List[PartnerTypeData]:
        """Метод для получения типов компаний для регистрации"""

    @abc.abstractmethod
    async def get_services(self) -> List[ServiceData]:
        """Метод для получения сервисов ЛКП"""

    @abc.abstractmethod
    async def get_data_by_inn(self, inn: str) -> Optional[PartnerByInnData]:
        """Метод для получения данных компании по инн"""

    @abc.abstractmethod
    async def registration_partner(self, body: RegistrationPartnerBody) -> bool:
        """Метод для регистрации пользователя"""

    @abc.abstractmethod
    async def get_bank_info(self, bic: str = None, inn: str = None) -> Dict[str, Any]:
        """Метод для получения информации о банке по БИК или ИНН"""

    @abc.abstractmethod
    async def check_supplier_exists(self, inn: str = None, email: str = None, phone: str = None) -> Dict[str, bool]:
        """Метод для проверки существования поставщика по email или по ИНН и телефону"""

    @abc.abstractmethod
    async def get_legitimacy_list(self) -> List[Dict[str, Any]]:
        """Метод для получения списка активных элементов легитимности, отсортированных по приоритету"""


class RegistrationService(AbstractRegistration):

    def __init__(self, client1c_container, client_corportal_container):
        self.__client1C = client1c_container.service()
        self.__client_corportal = client_corportal_container

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code >= 400:
            raise RegistrationException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise RegistrationException(*content.get("messages"))

    async def get_partner_types(self):
        data = await engine.find(PartnerType, PartnerType.active == True)  # noqa
        if not data:
            data = [
                PartnerType(code="supplier", name="Поставщик"),
                PartnerType(code="outsourcing", name="Аутсорсинг"),
            ]
            engine.save_all(data)

        return [PartnerTypeData(code=p_type.code, name=p_type.name) for p_type in data]

    async def get_services(self) -> List[ServiceData]:
        data = await engine.find(Service, Service.partner_view == True, sort=Service.title.asc())  # noqa

        return [
            ServiceData(code=service.code, title=service.title, description=service.description)
            for service in data
            if service.code != "supplier_form"
        ]

    async def get_data_by_inn(self, inn):
        dadata = Dadata(TOKEN_DADATA)
        result = dadata.suggest("party", inn)
        if len(result) == 0:
            return None

        short_name = ""
        name_info = result[0]["data"].get("name", {})
        for key in ("short_with_opf", "short", "full"):
            if key in name_info:
                short_name = name_info[key]
                break

        address = ""
        address_info = result[0]["data"].get("address", {})
        for key in ("value", "unrestricted_value"):
            if key in address_info:
                address = address_info[key]
                break

        idoc = Idoc1C()

        return {"short_name": short_name, "address": address, "is_supplier": idoc.check_is_supplier(inn)}

    async def registration_partner(self, body) -> dict:
        url = f"{LKP_CORPORTAL_URL}api/lkp/registrationSupplier.php"
        data = keys_to_camelcase(body.dict())
        del data["password"]
        content = await self.__client_corportal.post(url, data)
        self._validate(content)
        return content

    async def get_wares_groups(self) -> List[Dict]:
        url = f"{LKP_CORPORTAL_URL}api/lkp/waresGroups.php"

        mongo_service = UploadWaresGroupsAppContainer.service()
        data = await self.__client_corportal.get(url, MethodResult.Data)
        for item in data:
            segments = item.get("segments", [])
            segment_number = segments[0] if len(segments) > 0 else None
            existing_group = await mongo_service._wares_group_repository.get_by_segment_or_groupcode(
                segment_number=segment_number,
                group_code=item.get("group_code"),
            )
            if existing_group:
                item["paymentDeferment"] = existing_group.deferral
        return data

    async def get_bank_info(self, bic: str = None, inn: str = None) -> Dict[str, Any]:
        dadata = Dadata(TOKEN_DADATA)
        result = dadata.find_by_id(name="bank", query=(bic or inn))
        if len(result) == 0:
            return None
        bank_info = result[0]
        return bank_info

    async def check_supplier_exists(self, inn: str = None, email: str = None, phone: str = None) -> Dict[str, bool]:
        """
        Проверяет существование поставщика по email или по ИНН и телефону
        """
        if not email and not (inn and phone):
            raise RegistrationException("Необходимо указать email или ИНН и телефон поставщика")

        url = f"{LKP_CORPORTAL_URL}api/lkp/checkSupplier.php"
        params = {}

        if email:
            params["email"] = email
        elif inn and phone:
            params["inn"] = inn
            params["phone"] = phone

        try:
            response = await self.__client_corportal.get(url, MethodResult.Data, params=params)

            data = json.loads(response)
            if not data:
                return {"status": False}

            return data
        except Exception as e:
            raise RegistrationException(f"Ошибка при проверке существования поставщика: {str(e)}")

    async def get_legitimacy_list(self) -> List[Dict[str, Any]]:
        """
        Получает список активных элементов легитимности, отсортированных по приоритету
        """
        try:
            legitimacy_items = await engine.find(
                Legitimacy, 
                Legitimacy.enabled == True,  # noqa
                sort=Legitimacy.priority.asc()
            )
            
            return [
                {
                    "id": str(item.id),
                    "name": item.name,
                    "html": item.innerHTML,
                    "priority": item.priority,
                }
                for item in legitimacy_items
            ]
        except Exception as e:
            raise RegistrationException(f"Ошибка при получении списка легитимности: {str(e)}")
