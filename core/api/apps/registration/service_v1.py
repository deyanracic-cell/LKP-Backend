import abc
import dataclasses
import json
from typing import List
import requests

from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.models import PartnerType
from core.api.apps.registration.schemas.body import RegistrationPartnerBody
from core.api.apps.registration.schemas.data import PartnerTypeData, PartnerByInnData, WaresGroupData, ServiceData
from core.srv.config import INFO_INN_URL
from core.srv.db.mongodb import engine
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


@dataclasses.dataclass
class AbstractRegistration(abc.ABC):

    @abc.abstractmethod
    async def get_partner_types(self) -> List[PartnerTypeData]:
        """Метод для получения типов компаний для регистрации"""

    @abc.abstractmethod
    async def get_wares_groups(self) -> List[WaresGroupData]:
        """Метод для получения группы товаров"""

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

    async def get_wares_groups(self):
        return [
            {"name": 'группа1', "code": "группа 1"},
            {"name": 'группа2', "code": "группа 2"},
            {"name": 'группа3', "code": "группа 3"},
            {"name": 'группа4', "code": "группа 4"},
            {"name": 'группа5', "code": "группа 5"},
            {"name": 'группа6', "code": "группа 6"},
            {"name": 'группа7', "code": "группа 7"},
            {"name": 'группа8', "code": "группа 8"},
            {"name": 'группа9', "code": "группа 9"},
            {"name": 'группа10', "code": "группа 10"},
            {"name": 'группа11', "code": "группа 11"},
            {"name": 'группа2', "code": "группа 2"},
            {"name": 'группа3', "code": "группа 3"},
            {"name": 'группа4', "code": "группа 4"},
            {"name": 'группа5', "code": "группа 5"},
            {"name": 'группа6', "code": "группа 6"},
            {"name": 'группа7', "code": "группа 7"},
            {"name": 'группа8', "code": "группа 8"},
            {"name": 'группа9', "code": "группа 9"},
            {"name": 'группа10', "code": "группа 10"},
            {"name": 'группа11', "code": "группа 11"},
            {"name": 'группа2', "code": "группа 2"},
            {"name": 'группа3', "code": "группа 3"},
            {"name": 'группа4', "code": "группа 4"},
            {"name": 'группа5', "code": "группа 5"},
            {"name": 'группа6', "code": "группа 6"},
            {"name": 'группа7', "code": "группа 7"},
            {"name": 'группа8', "code": "группа 8"},
            {"name": 'группа9', "code": "группа 9"},
            {"name": 'группа10', "code": "группа 10"},
            {"name": 'группа11', "code": "группа 11"},
            {"name": 'группа2', "code": "группа 2"},
            {"name": 'группа3', "code": "группа 3"},
            {"name": 'группа4', "code": "группа 4"},
            {"name": 'группа5', "code": "группа 5"},
            {"name": 'группа6', "code": "группа 6"},
            {"name": 'группа7', "code": "группа 7"},
            {"name": 'группа8', "code": "группа 8"},
            {"name": 'группа9', "code": "группа 9"},
            {"name": 'группа10', "code": "группа 10"},
            {"name": 'группа11', "code": "группа 11"},
        ]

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
        return True
