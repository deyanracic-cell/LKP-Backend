import abc
import dataclasses
import json
from typing import List

from dadata import Dadata

from core.api.apps.form_supplier.entities import OrganizationsTypes, OrganizationsStatusTrademark, CommercialOfferTypes, \
    MethodOfSendingGoods, ConditionsOfSendingGoods, FreeDeliverySupplier, TempModesCargo, TaxSystemsCargo
from core.api.apps.form_supplier.exceptions import FormSupplierException
from core.api.apps.form_supplier.mappers import organizations_types_to_result, organization_status_trademark_to_result, \
    commercial_offer_types_to_result, method_sending_to_result, conditions_sending_to_result, free_delivery_to_result, \
    temp_modes_to_result, tax_systems_to_result
from core.api.apps.form_supplier.schemas.data import SupplierByNameData, OrganizationTypeData, ValueLabelData, \
    FreeDeliveryData, TempModeData, TaxSystemData
from core.srv.config import TOKEN_DADATA, DADATA_COUNT_RES


@dataclasses.dataclass
class AbstractFormSupplier(abc.ABC):
    @abc.abstractmethod
    async def get_data_by_name(self, inn: str) -> SupplierByNameData:
        """Метод для получения данных компании по части названия"""

    @abc.abstractmethod
    async def get_organization_types(self) -> List[OrganizationTypeData]:
        """Метод для получения типов организаций"""

    @abc.abstractmethod
    async def get_organization_status_trademark(self) -> List[ValueLabelData]:
        """Метод для получения Статус в отношении категории или ТМ"""

    @abc.abstractmethod
    async def get_commercial_offer_types(self) -> List[ValueLabelData]:
        """Метод для получения Вид коммерческого предложения * (Статус договора)"""

    @abc.abstractmethod
    async def get_method_sending(self) -> List[ValueLabelData]:
        """Метод для получения Способ отправки грузов"""

    @abc.abstractmethod
    async def get_conditions_sending(self) -> List[ValueLabelData]:
        """Метод для получения Условия отправки грузов"""

    @abc.abstractmethod
    async def get_free_delivery(self) -> List[FreeDeliveryData]:
        """Метод для получения Бесплатная доставка Поставщика до"""

    @abc.abstractmethod
    async def get_temp_modes(self) -> List[TempModeData]:
        """Метод для получения Рекомендуемый температурный режим для грузов"""

    @abc.abstractmethod
    async def get_tax_systems(self) -> List[TaxSystemData]:
        """Метод для получения Система налогообложения"""

    @abc.abstractmethod
    async def get_cities(self) -> List[ValueLabelData]:
        """Метод для получения Городов"""

    @abc.abstractmethod
    async def get_areas(self) -> List[ValueLabelData]:
        """Метод для получения Охвата"""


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

    async def get_organization_types(self):
        result = []
        for key in OrganizationsTypes:
            result.append(organizations_types_to_result(key))
        return result

    async def get_organization_status_trademark(self):
        result = []
        for key in OrganizationsStatusTrademark:
            result.append(organization_status_trademark_to_result(key))
        return result

    async def get_commercial_offer_types(self):
        result = []
        for key in CommercialOfferTypes:
            result.append(commercial_offer_types_to_result(key))
        return result

    async def get_method_sending(self):
        result = []
        for key in MethodOfSendingGoods:
            result.append(method_sending_to_result(key))
        return result

    async def get_conditions_sending(self):
        result = []
        for key in ConditionsOfSendingGoods:
            result.append(conditions_sending_to_result(key))
        return result

    async def get_free_delivery(self):
        result = []
        for key in FreeDeliverySupplier:
            result.append(free_delivery_to_result(key))
        return result

    async def get_temp_modes(self):
        result = []
        for key in TempModesCargo:
            result.append(temp_modes_to_result(key))
        return result

    async def get_tax_systems(self):
        result = []
        for key in TaxSystemsCargo:
            result.append(tax_systems_to_result(key))
        return result

    async def get_cities(self):
        result = [{"value": "До РЦ Хабаровск", "label": "До РЦ Хабаровск"},
                  {"value": "г. Хабаровск", "label": "г. Хабаровск"}]
        return result

    async def get_areas(self):
        result = [{"value": "Армения", "label": "Армения"}, {"value": "Артем", "label": "Артем"}]
        return result
