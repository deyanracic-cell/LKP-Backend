import abc
import dataclasses
import json
import os
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import aioredis
from loguru import logger
from odmantic import ObjectId
from pydantic.v1.json import pydantic_encoder
from starlette.concurrency import run_in_threadpool

from core.api.apps.auth.models import User
from core.api.apps.form_supplier.entities import (
    CommercialOfferTypes,
    ConditionsOfSendingGoods,
    Contacts,
    FreeDeliverySupplier,
    MethodOfSendingGoods,
    OrganizationsStatusTrademark,
    OrganizationsTypes,
    TaxSystemsCargo,
    TempModesCargo,
    TransferOfOwnership,
)
from core.api.apps.form_supplier.exceptions import FormSupplierException
from core.api.apps.form_supplier.mappers import (
    commercial_offer_types_to_result,
    conditions_sending_to_result,
    contacts_to_result,
    free_delivery_to_result,
    method_sending_to_result,
    organization_status_trademark_to_result,
    organizations_types_to_result,
    tax_systems_to_result,
    temp_modes_to_result,
    transfer_of_ownership_to_result,
)
from core.api.apps.form_supplier.models import (
    CommercialOfferFile,
    CommercialTermsRule,
    DiaDocStatuses,
    FormSupplier,
    FormSupplierFourthStep,
    FormSupplierHistory,
    FormSupplierStatuses,
    ProviderEDO,
    StandardFormContract,
    UploadFileFormSupplierHistory,
)
from core.api.apps.form_supplier.schemas.body import FormSupplierBody, FormSupplierFileAdd
from core.api.apps.form_supplier.schemas.data import (
    CityData,
    CommercialTermsRuleData,
    ContactData,
    FileData,
    FileUploadData,
    FormStatusCorportal,
    FreeDeliveryData,
    OrganizationTypeData,
    ProviderEDOData,
    StandardFormContractData,
    SupplierByNameData,
    TaxSystemData,
    TempModeData,
    ValueLabelData,
)
from core.api.apps.form_supplier.schemas.messages import FormStatusKafkaMessageData
from core.api.apps.form_supplier.schemas.responses import FormSupplierEditData
from core.api.apps.notifications.schemas.body import NotificationCreateBody
from core.api.apps.notifications.service_v1 import AbstractNotifications
from core.base.data import ObjectData

# Удалены прямые импорты старых API - используем протоколы
from core.srv.config import DADATA_COUNT_RES, DOCS_DIR, DOCS_URL, LKP_1C_URL, LKP_CORPORTAL_URL
from core.srv.db.mongodb import engine
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult
from core.srv.services.core.services import BaseService
from core.srv.services.kafka.services import AbstractKafka
from core.srv.services.protocols import (
    Client1cProtocol,
    CorPortalProtocol,
    DaDataProtocol,
    DiadocProtocol,
    IdocProtocol,
)
from core.srv.settings import settings


@dataclasses.dataclass
class AbstractFormSupplier(abc.ABC):
    __client1C: AbstractClient1c
    __client_corportal: AbstractClient1c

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
    async def get_transfer_of_ownership(self) -> List[ValueLabelData]:
        """Метод для получения Переход права собственности"""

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
    async def get_contacts(self) -> List[ContactData]:
        """Метод для получения списка контактов"""

    @abc.abstractmethod
    async def get_cities(self) -> List[CityData]:
        """Метод для получения Городов"""

    @abc.abstractmethod
    async def get_formats(self) -> List[ObjectData]:
        """Метод для получения Форматов торговой сети"""

    @abc.abstractmethod
    async def get_files(self) -> List[FileData]:
        """Метод для получения файлов для прикрепления к анкете"""

    @abc.abstractmethod
    async def post_file(self, body: FormSupplierFileAdd) -> FileUploadData:
        """Метод для сохранения файла для прикрепления к анкете"""

    @abc.abstractmethod
    async def delete_file(self, form_id: str, id: str) -> bool:
        """Метод для удаления файла, прикрепленного к анкете"""

    @abc.abstractmethod
    async def registration_partner_steps(self, user: User, body: FormSupplierBody) -> FormSupplier:
        """Метод для сохранения анкеты"""

    @abc.abstractmethod
    async def get_active_form(self, user_login: str, status: str | None) -> Optional[FormSupplier]:
        """Метод для получения активной анкеты"""

    @abc.abstractmethod
    async def save_form_corportal(self, body: FormSupplierBody) -> FormSupplier:
        """Метод для отправления анкеты на корпортал"""

    @abc.abstractmethod
    async def check_status_form_corportal(self, email: str) -> Optional[FormStatusCorportal]:
        """Метод для проверки статуса анкеты на корпортале"""

    @abc.abstractmethod
    async def get_commercial_terms_rule(self) -> List[CommercialTermsRuleData]:
        """Метод для получения списка правил коммерческих условий"""

    @abc.abstractmethod
    async def get_providers_edo(self) -> List[ProviderEDOData]:
        """Метод для получения провайдеров ЭДО"""

    @abc.abstractmethod
    async def get_standard_forms(self) -> List[StandardFormContractData]:
        """Метод для получения типовых форм договора"""


class FormSupplierService(AbstractFormSupplier):
    def __init__(
        self,
        client1c_service: Client1cProtocol,
        corportal_service: CorPortalProtocol,
        dadata_service: DaDataProtocol,
        diadoc_service: DiadocProtocol,
        idoc_service: IdocProtocol,
        documents_container=None,
    ):
        """Инициализация сервиса с протоколами внешних сервисов.

        Args:
            client1c_service: Протокол для взаимодействия с 1C
            corportal_service: Протокол для взаимодействия с корпоративным порталом
            dadata_service: Протокол для взаимодействия с DaData
            diadoc_service: Протокол для взаимодействия с Diadoc
            idoc_service: Протокол для взаимодействия с Idoc 1C
            documents_container: Контейнер для сервиса документов (новая функциональность)
        """
        self._client1c = client1c_service
        self._corportal = corportal_service
        self._dadata = dadata_service
        self._diadoc = diadoc_service
        self._idoc = idoc_service
        # Поддержка новой функциональности documents
        self.__document_code_mapping_service = None
        if documents_container:
            self.__document_code_mapping_service = documents_container.document_code_mapping_service()
