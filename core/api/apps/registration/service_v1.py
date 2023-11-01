import abc
import dataclasses
import json
from typing import List
import requests

from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.models import PartnerType
from core.api.apps.registration.schemas.body import RegistrationPartnerBody
from core.api.apps.registration.schemas.data import PartnerTypeData, PartnerByInnData, ServiceData
from core.srv.config import INFO_INN_URL, LKP_1C_URL, LKP_CORPORTAL_URL
from core.srv.db.mongodb import engine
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
    async def get_data_by_inn(self, inn: str) -> PartnerByInnData:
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
            data = [PartnerType(code='supplier', name='Поставщик'), PartnerType(code='outsourcing', name='Аутсорсинг'),
                    PartnerType(code='tc', name='Транспортная компания'),
                    PartnerType(code='customer', name='Заказчик транспортных услуг')]
            engine.save_all(data)
        return data

    async def get_services(self):
        return [
            {"name": 'Ассортиментная матрица', "code": "Ассортиментная матрица"},
            {"name": 'Аутсорсинг', "code": "Аутсорсинг"},
            {"name": 'Диспетчер документов', "code": "Диспетчер документов"},
            {"name": 'Изменение цен прайса', "code": "Изменение цен прайса"},
            {"name": 'Мерчендайзинг', "code": "Мерчендайзинг"},
            {"name": 'Недопоставки', "code": "Недопоставки"},
            {"name": 'Промо-акции', "code": "Промо-акции"},
            {"name": 'Формирование номенклатуры', "code": "Формирование номенклатуры"},
        ]

    async def get_data_by_inn(self, inn):
        url = INFO_INN_URL + f'?{inn}'
        return requests.get(url).json()

    async def registration_partner(self, body):
        url = f'{LKP_CORPORTAL_URL}registrationSupplier.php'
        content = await self.__client_corportal.post(url, keys_to_camelcase(body.dict()))
        self._validate(content)
        return True
