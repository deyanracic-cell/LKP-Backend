import abc
import dataclasses
import json
from typing import List

from core.api.apps.registration.exceptions import RegistrationException
from core.api.apps.registration.models import PartnerType
from core.api.apps.registration.schemas.data import PartnerTypeData, PartnerByInnData
from core.srv.db.mongodb import engine
from core.srv.services.client_1c.services.client_1c import AbstractClient1c


@dataclasses.dataclass
class AbstractRegistration(abc.ABC):

    @abc.abstractmethod
    async def get_partner_types(self) -> List[PartnerTypeData]:
        """Метод для получения типов компаний для регистрации"""

    @abc.abstractmethod
    async def get_data_by_inn(self, inn: str) -> PartnerByInnData:
        """Метод для получения данных компании по инн"""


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

    async def get_data_by_inn(self, inn):
        return {"name": 'тестовое наименование', "address": "тестовый адрес"}
