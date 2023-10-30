import abc
import dataclasses
import json
from dadata import Dadata

import requests

from core.api.apps.form_supplier.exceptions import FormSupplierException
from core.api.apps.form_supplier.schemas.data import SupplierByNameData
from core.srv.config import TOKEN_DADATA, DADATA_COUNT_RES


@dataclasses.dataclass
class AbstractFormSupplier(abc.ABC):
    @abc.abstractmethod
    async def get_data_by_name(self, inn: str) -> SupplierByNameData:
        """Метод для получения данных компании по части названия"""


class FormSupplierService(AbstractFormSupplier):

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception(f'при получении данных произошла ошибка')

        if not isinstance(content, dict) and content.status_code >= 400:
            raise FormSupplierException(*json.loads(content.body).get('messages'))

        if content.get('error'):
            raise FormSupplierException(*content.get('messages'))

    async def get_data_by_name(self, text):
        dadata = Dadata(TOKEN_DADATA)
        result = dadata.suggest("party", text, DADATA_COUNT_RES)
        return result
