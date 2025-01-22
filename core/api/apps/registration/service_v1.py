import abc
import dataclasses
import json
from typing import List, Optional

from dadata import Dadata

from core.api.apps.auth.models import Service
from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.models import PartnerType
from core.api.apps.registration.schemas.body import RegistrationPartnerBody
from core.api.apps.registration.schemas.data import PartnerTypeData, PartnerByInnData, ServiceData
from core.srv.config import LKP_CORPORTAL_URL, TOKEN_DADATA
from core.srv.db.mongodb import engine
from core.srv.api.idoc_1c import Idoc1C
from core.srv.func.func import keys_to_camelcase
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


class RegistrationService(AbstractRegistration):

    def __init__(self, client1c_container, client_corportal_container):
        self.__client1C = client1c_container.service()
        self.__client_corportal = client_corportal_container

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code >= 400:
            raise RegistrationException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise RegistrationException(*content.get('messages'))

    async def get_partner_types(self):
        data = await engine.find(PartnerType, PartnerType.active == True)
        if not data:
            data = [PartnerType(code='supplier', name='Поставщик'),
                    PartnerType(code='outsourcing', name='Аутсорсинг'),
                    PartnerType(code='tc', name='Транспортная компания'),
                    PartnerType(code='customer', name='Заказчик транспортных услуг')]
            engine.save_all(data)

        return [
            PartnerTypeData(
                code=p_type.code,
                name=p_type.name
            ) for p_type in data
        ]

    async def get_services(self):
        data = await engine.find(Service, Service.partner_view == True, sort=Service.title.asc())

        return [
            ServiceData(
                code=service.code,
                title=service.title,
                description=service.description
            ) for service in data
        ]

    async def get_data_by_inn(self, inn):
        dadata = Dadata(TOKEN_DADATA)
        result = dadata.suggest("party", inn)
        if len(result) == 0:
            return None

        short_name = ''
        name_info = result[0]['data'].get('name', {})
        for key in ('short_with_opf', 'short', 'full'):
            if key in name_info:
                short_name = name_info[key]
                break

        address = ''
        address_info = result[0]['data'].get('address', {})
        for key in ('value', 'unrestricted_value'):
            if key in address_info:
                address = address_info[key]
                break

        idoc = Idoc1C()

        return {
            'short_name': short_name,
            'address': address,
            'is_supplier': idoc.check_is_supplier(inn)
        }

    async def registration_partner(self, body) -> dict:
        url = f'{LKP_CORPORTAL_URL}api/lkp/registrationSupplier.php'
        data = keys_to_camelcase(body.dict())
        del data['password']
        content = await self.__client_corportal.post(url, data)
        self._validate(content)
        return content

    async def get_wares_groups(self):
        # TODO не тесте метод не работает
        # url = f'{LKP_CORPORTAL_URL}api/lkp/wares_groups.php'
        url = 'https://corportal.samberi.com/api/lkp/wares_groups.php'

        data = await self.__client_corportal.get(url, MethodResult.Data)
        for item in data:
            for key in ['group_code', 'group_type_id', 'paymentDeferment']:
                value = item.get(key)
                if value:
                    item[key] = int(value)
        return data

