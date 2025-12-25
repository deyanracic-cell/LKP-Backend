"""
Формирование анкеты поставщика
"""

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
from core.api.apps.customer.models import Customer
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
from core.api.apps.form_supplier.exceptions import FormSupplierException, FormSupplierFileUploadException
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
from core.srv.config import DADATA_COUNT_RES, DOCS_DIR, DOCS_URL
from core.srv.db.mongodb import engine
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c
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
    """Абстрактный класс для сервиса формирования анкеты поставщика"""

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

    @abc.abstractmethod
    async def find_form_for_edit(self, email: str, inn: str, name: str):
        """Метод для поиска анкеты по ИНН и наименованию для предоставления доступа к редактированию"""


class FormSupplierService(AbstractFormSupplier):
    """Сервис формирования анкеты поставщика"""

    def __init__(
        self,
        client1c_service: Client1cProtocol,
        corportal_service: CorPortalProtocol,
        dadata_service: DaDataProtocol,
        diadoc_service: DiadocProtocol,
        idoc_service: IdocProtocol,
        validation_service=None,
        documents_container=None,
    ):
        """Инициализация сервиса с протоколами внешних сервисов.

        Args:
            client1c_service: Протокол для взаимодействия с 1C
            corportal_service: Протокол для взаимодействия с корпоративным порталом
            dadata_service: Протокол для взаимодействия с DaData
            diadoc_service: Протокол для взаимодействия с Diadoc
            idoc_service: Протокол для взаимодействия с Idoc 1C
            documents_container: Контейнер для сервиса документов
        """
        self._client1c = client1c_service
        self._corportal = corportal_service
        self._dadata = dadata_service
        self._diadoc = diadoc_service
        self._idoc = idoc_service
        self._validation = None
        self.__document_code_mapping_service = None
        if validation_service:
            self._validation = validation_service.validators_code_mapping_service()
        if documents_container:
            self.__document_code_mapping_service = documents_container.document_code_mapping_service()

    @staticmethod
    def _validate(content):
        if not content:
            raise Exception("при получении данных произошла ошибка")

        if not isinstance(content, dict) and content.status_code >= 400:
            raise FormSupplierException(*json.loads(content.body).get("messages"))

        if content.get("error"):
            raise FormSupplierException(*content.get("messages"))

    @staticmethod
    def _get_organization_type_code(organization_type_value: str, inn: str = None) -> str:
        """
        Получить код типа организации по типу организации и ИНН

        Args:
            organization_type_value: Тип организации из формы
            inn: ИНН для дополнительной валидации (12 цифр = ИП, 10 цифр = Юридическое лицо)

        Returns:
            Код типа организации (LEGAL, INDIVIDUAL, FARMING, PERSON)
        """
        # Сначала пытаемся сопоставить по типу организации из формы
        for org_type in OrganizationsTypes:
            if org_type.value == organization_type_value:
                if org_type == OrganizationsTypes.LEGAL:
                    return "LEGAL"
                elif org_type == OrganizationsTypes.INDIVIDUAL:
                    return "INDIVIDUAL"
                elif org_type == OrganizationsTypes.FARMING:
                    return "FARMING"
                elif org_type == OrganizationsTypes.PERSON:
                    return "PERSON"

        if inn and inn.isdigit():
            if len(inn) == 10:
                return "LEGAL"  # Юридическое лицо
            elif len(inn) == 12:
                return "INDIVIDUAL"  # ИП (по умолчанию для физлиц)

        return "INDIVIDUAL"

    async def get_data_by_name(self, text):
        """Получение данных компании по названию через DaData протокол."""
        try:
            # Используем протокол вместо прямого вызова DaData
            result = await self._dadata.suggest_party(text, count=DADATA_COUNT_RES)
            return result
        except Exception as e:
            logger.error(f"Ошибка получения данных по названию '{text}': {str(e)}")
            return []

    async def get_organization_types(self):
        """Получение типов организаций через DaData протокол."""
        result = []
        for key in OrganizationsTypes:
            result.append(organizations_types_to_result(key))
        return result

    async def get_organization_status_trademark(self):
        """Получение статусов организаций относительно торговой марки через DaData протокол."""
        result = []
        for key in OrganizationsStatusTrademark:
            result.append(organization_status_trademark_to_result(key))
        return result

    async def get_commercial_offer_types(self):
        """Получение типов коммерческих предложений через DaData протокол."""
        result = []
        for key in CommercialOfferTypes:
            result.append(commercial_offer_types_to_result(key))
        return result

    async def get_method_sending(self):
        """Получение способов отправки грузов через DaData протокол."""
        result = []
        for key in MethodOfSendingGoods:
            result.append(method_sending_to_result(key))
        return result

    async def get_conditions_sending(self):
        """Получение условий отправки грузов через DaData протокол."""
        result = []
        for key in ConditionsOfSendingGoods:
            result.append(conditions_sending_to_result(key))
        return result

    async def get_free_delivery(self):
        """Получение данных о бесплатной доставке через DaData протокол."""
        result = []
        for key in FreeDeliverySupplier:
            result.append(free_delivery_to_result(key))
        return result

    async def get_temp_modes(self):
        """Получение температурных режимов через DaData протокол."""
        result = []
        for key in TempModesCargo:
            result.append(temp_modes_to_result(key))
        return result

    async def get_tax_systems(self):
        """Получение систем налогообложения через DaData протокол."""
        result = []
        for key in TaxSystemsCargo:
            result.append(tax_systems_to_result(key))
        return result

    async def get_contacts(self):
        """Получение списка контактов через DaData протокол."""
        result = []
        for key in Contacts:
            result.append(contacts_to_result(key))
        return result

    async def get_transfer_of_ownership(self):
        """Получение способов перехода права собственности через DaData протокол."""
        result = []
        for key in TransferOfOwnership:
            result.append(transfer_of_ownership_to_result(key))
        return result

    async def get_cities(self):
        """Получение списка городов через 1C протокол."""
        content = await self._client1c.get_cities()
        self._validate(content)
        return content.get("data")

    async def get_formats(self):
        """Получение списка форматов торговой сети через 1C протокол."""
        return [
            {"id": "суперсторы ", "value": "суперсторы "},
            {"id": "супермаркеты ", "value": "супермаркеты "},
            {"id": "дискаунтеры ", "value": "дискаунтеры "},
            {"id": "минимаркеты ", "value": "минимаркеты "},
        ]

    async def get_files(self):
        """Получение списка файлов через 1C протокол."""
        data = await engine.find(CommercialOfferFile)
        return FileData.many_from_odm(data) if data else []

    @staticmethod
    def _path(filename):
        """Получение пути к файлу."""
        rel_url = "/".join((DOCS_URL, filename))
        abs_url = settings.SERVER_URL + rel_url
        file_path = os.path.join(DOCS_DIR, filename)
        return {"abs_url": abs_url, "file_path": file_path}

    def _repair_form(self, form: FormSupplier):
        """Исправление формы."""
        # Временный метод, исправить неверно сохраненные старые данные в анкете
        if form.second_step is not None and form.second_step.contact_of_provider_table is not None:
            for contact in form.second_step.contact_of_provider_table:
                if contact.time_range is not None and len(contact.time_range) > 0:
                    values = []
                    for value in contact.time_range:
                        for format in ("%H:%M", "%Y-%m-%d %H:%M:%S"):
                            try:
                                value = datetime.strptime(value, format).strftime("%H:%M")
                                continue
                            except ValueError:
                                pass
                        values.append(value)
                    contact.time_range = values

    async def post_file(self, body):
        """Загрузка файла."""
        file = body.file
        try:
            data = await engine.find_one(FormSupplier, FormSupplier.id == ObjectId(body.form_id))
            if data is None:
                raise FormSupplierException("Анкета не найдена")
            filename_user = file.filename
            filename = str(uuid.uuid4())
            filename = filename + "." + filename_user.split(".")[-1]
            path_user = self._path(filename_user)
            path = self._path(filename)

            contents = await file.read()
            await run_in_threadpool(lambda: open(path.get("file_path"), "wb").write(contents))

            if body.code_file == "0":
                result = self._validation.validate_excel_file(contents, filename_user)
                if not result["is_valid"]:
                    error_message = ""
                    if result["missing_columns"]:
                        error_message += (
                            f"Ошибка валидации прайс листа. Отсутствуют колонки: "
                            f"{', '.join(result['missing_columns'])}. "
                        )
                    if "error" in result:
                        error_message += result["error"]

                    raise FormSupplierFileUploadException(status_code=400, detail=error_message)

            file_model = UploadFileFormSupplierHistory(
                code_file=body.code_file,
                file_user_name=filename_user,
                path_user=path_user.get("abs_url"),
                path_abs=path.get("abs_url"),
                path_real=path.get("file_path"),
            )
            if data.fourth_step is None:
                file_list = [file_model]
            else:
                file_list = data.fourth_step.file_list
                file_list.append(file_model)

            data.fourth_step = FormSupplierFourthStep(file_list=file_list)
            await engine.save(data)
        except Exception as e:
            logger.error(f"Ошибка при загрузке файла {file.filename}: {e}")
            raise FormSupplierException(f"Ошибка при загрузке файла {file.filename}")
        finally:
            await file.seek(0)
            await file.close()

        return file_model

    async def delete_file(self, form_id, id):
        """Удаление файла."""
        try:
            data = await engine.find_one(FormSupplier, FormSupplier.id == ObjectId(form_id))
            if data is None:
                raise FormSupplierException("Анкета не найдена")

            file = list(filter(lambda x: x.id == ObjectId(id), data.fourth_step.file_list))[0]
            file_path = file.path_real
            if os.path.isfile(file_path):
                os.remove(file_path)
            data.fourth_step = FormSupplierFourthStep(
                file_list=list(filter(lambda x: x.id != ObjectId(id), data.fourth_step.file_list))
            )
            await engine.save(data)
        except Exception as e:
            raise FormSupplierException(f"Ошибка при удалении файла {e}")
        return True

    async def registration_partner_steps(self, user: User, body: FormSupplierBody):
        """Регистрация партнера."""
        try:
            id = body.id
            data = body.dict()
            data["date"] = datetime.now()
            del data["id"]

            # FIXME-020: Добавляем обязательные поля времени для Pydantic v2
            if data["created_at"] is None:
                data["created_at"] = datetime.now()
            if data["updated_at"] is None:
                data["updated_at"] = datetime.now()

            if id:
                data["id"] = ObjectId(id)
                model_form = await engine.find_one(FormSupplier, FormSupplier.id == ObjectId(id))
                if not model_form.user_login == user.login:
                    raise FormSupplierException("Нет прав на форму")

                if not self.can_edit_form(model_form):
                    raise FormSupplierException("Вы не можете редактировать в этом статусе")

                model_form_data = FormSupplier(**data)
                self._repair_form(model_form_data)
                model_form.first_step = model_form_data.first_step
                if model_form_data.second_step:
                    model_form.second_step = model_form_data.second_step
                if model_form_data.third_step:
                    model_form.third_step = model_form_data.third_step
                if model_form_data.fourth_step:
                    model_form.fourth_step = model_form_data.fourth_step
            else:
                model_form = FormSupplier(**data)
                items = await engine.find(
                    FormSupplier, {"user_login": model_form.user_login, "status": FormSupplierStatuses.ACTIVE.value}
                )
                for item in items:
                    await engine.delete(item)
            res = await engine.save(model_form)
            if not id:
                model_history = FormSupplierHistory(form_id=str(model_form.id), status=model_form.status)
                await engine.save(model_history)

            if res:
                data["id"] = model_form.id

        except Exception as e:
            raise FormSupplierException(f"Ошибка при сохранении анкеты {e}")
        return data

    def can_edit_form(self, form):
        """Проверка возможности редактирования формы."""
        if form is None:
            return False
        try:
            return FormSupplierStatuses(form.status).can_edit
        except ValueError:
            return False

    async def get_active_form(self, user_login, status):
        """Получение активной формы."""
        params = {"user_login": user_login}
        if status:
            params["status"] = status
        data = await engine.find_one(FormSupplier, params, FormSupplier.status != FormSupplierStatuses.DELETED.value)
        return data

    async def find_form_for_edit(self, email: str, inn: str, name: str) -> FormSupplierEditData:
        """
        Поиск анкеты по ИНН и наименованию для предоставления доступа к редактированию.

        Args:
            email: Email пользователя
            inn: ИНН компании
            name: Наименование компании (поддерживает частичное совпадение)

        Returns:
            FormSupplierEditData: Данные анкеты для редактирования

        Raises:
            FormSupplierException: Если анкета не найдена
        """
        logger.info(f"Поиск анкеты для редактирования: email={email}, inn={inn}, name={name}")

        # Поиск анкеты по ИНН и наименованию в первом шаге
        query = {}
        if email:
            query["user_login"] = email
        if inn:
            query["first_step.inn"] = inn
        if name:
            query["first_step.full_name"] = {"$regex": name, "$options": "i"}

        form = await engine.find_one(FormSupplier, query)

        if form is None:
            logger.warning(f"Анкета не найдена: email={email}, inn={inn}, name={name}")
            raise FormSupplierException("Анкета с указанными ИНН и наименованием не найдена")

        # Определяем статус для получения status_name
        try:
            status_obj = FormSupplierStatuses(form.status)
            status_name = status_obj.status_name
        except ValueError:
            status_name = "Неизвестный статус"

        form_data = keys_to_camelcase(form.model_dump())

        logger.info(f"Анкета найдена успешно: form_id={form.id}, status={form.status}")

        return FormSupplierEditData(
            email=email,
            inn=form.first_step.inn,
            login=form.user_login,
            name=form.first_step.full_name,
            form_date=form.created_at,
            questionnaire_required=True,
            questionnaire_can_edit=True,
            status=form.status,
            status_name=status_name,
            form_data=form_data,
        )

    async def save_form_corportal(self, body):
        """Сохранение формы поставщика в корпоративном портале через протокол."""
        try:
            body_dict = body.dict()
            third_step = body_dict.pop("third_step")
            data = keys_to_camelcase(body_dict)
            data["thirdStep"] = third_step

            # Сопоставить коды документов, если сервис доступен
            if (
                self.__document_code_mapping_service
                and body.fourth_step
                and body.fourth_step.file_list
                and body.first_step
                and body.first_step.type
            ):

                # Получить код типа организации (с валидацией по ИНН)
                org_type_code = self._get_organization_type_code(body.first_step.type, body.first_step.inn)

                # Сопоставить коды файлов для СЭД системы
                mapped_files = await self.__document_code_mapping_service.map_file_codes_for_sed(
                    body.fourth_step.file_list, org_type_code
                )
                # Обновить данные с сопоставленными кодами файлов
                if "fourthStep" in data and "fileList" in data["fourthStep"]:
                    for i, mapped_file in enumerate(mapped_files):
                        if i < len(data["fourthStep"]["fileList"]):
                            data["fourthStep"]["fileList"][i]["codeFile"] = mapped_file.code_file
                logger.info(
                    f"Успешно сопоставлено {len(mapped_files)} кодов файлов для типа организации {org_type_code}"
                )

            # diadoc
            diadoc_contrs = data["firstStep"].pop("diadocCounteragents")
            data["firstStep"]["BoxId"] = None if diadoc_contrs is None else diadoc_contrs["boxId"]
            if data["firstStep"].get("documentManagerNumber") != "Б/Н":
                data["firstStep"]["documentManager"] = (
                    f"{data['firstStep'].get('documentManager')} "
                    f"№ {data['firstStep'].get('documentManagerNumber')} "
                    f"от {data['firstStep'].get('dateBegin')}"
                )

            if data["firstStep"].get("documentViceManagerNumber") != "Б/Н":
                data["firstStep"]["documentViceManager"] = (
                    f"{data['firstStep'].get('documentViceManager')} "
                    f"№ {data['firstStep'].get('documentViceManagerNumber')} "
                    f"от {data['firstStep'].get('dateBeginDover')}"
                )

            # Используем протокол вместо прямого HTTP-вызова
            content = await self._corportal.save_form(data)
            self._validate(content)
            if not content.get("error") and body.id:
                # измним статус на  sent
                form = await engine.find_one(FormSupplier, FormSupplier.id == ObjectId(body.id))
                offer_id = content.get("offer_id")
                if isinstance(offer_id, int):
                    offer_id = str(offer_id)
                form.offer_id = offer_id
                form.status = FormSupplierStatuses.SENT.value
                form.sent_at = datetime.now()
                logger.info(f"Анкета отправлена на корпортал: form_id={form.id}, offer_id={offer_id}")
                await engine.save(form)

                # Set main_user flag for first user who submitted form with this INN and supplier
                await self._set_main_user_flag(form.user_login, body)

            return True
        except Exception as e:
            logger.error(f"Ошибка сохранения формы в корпоративном портале: {str(e)}")
            raise FormSupplierException(f"Не удалось сохранить форму: {str(e)}")

    async def _set_main_user_flag(self, user_login: str, body: FormSupplierBody):
        """
        Установка флага main_user для первого пользователя, отправившего форму с данным ИНН и контрагентом.

        Args:
            user_login: Логин пользователя, отправившего форму
            body: Тело формы поставщика с ИНН и данными контрагента
        """
        try:
            user = await engine.find_one(User, User.login == user_login)
            if not user:
                return

            # Извлекаем ИНН и код контрагента из формы
            inn = body.first_step.inn if body.first_step else None
            if not inn:
                return

            # Получаем список Customer IDs пользователя (новый подход)
            customer_ids = user.customers if user.customers else []

            # Запасной вариант: старый подход через suppliers, если customers пусты
            if not customer_ids and user.suppliers:
                supplier_codes = []
                for supplier in user.suppliers:
                    if isinstance(supplier, dict):
                        code = supplier.get("supplier_code") or supplier.get("id")
                        if code:
                            supplier_codes.append(str(code))

                # Найти соответствующие Customer по кодам
                if supplier_codes:
                    customers = await engine.find(Customer, Customer.code.in_(supplier_codes))
                    customer_ids = [c.id for c in customers]

            if not customer_ids:
                return

            # Проверяем наличие main_user для каждого контрагента
            for customer_id in customer_ids:
                existing_main_users = await engine.find(
                    User,
                    {
                        "inn": inn,
                        "customers": customer_id,
                        "main_user": True,
                    },
                )

                # Если нет главного пользователя с таким ИНН и контрагентом, назначаем текущего
                if not existing_main_users:
                    user.main_user = True
                    await engine.save(user)

                    # Получаем код контрагента для логирования
                    customer = await engine.find_one(Customer, Customer.id == customer_id)
                    supplier_code = customer.code if customer else str(customer_id)

                    logger.info(
                        f"Установлен main_user=True для пользователя {user_login} с ИНН {inn} и "
                        f"контрагентом {supplier_code}"
                    )
                    break  # Only need to set once

        except Exception as e:
            logger.error(f"Error setting main_user flag for {user_login}: {str(e)}")

    async def check_status_form_corportal(self, email):
        """Проверка статуса формы в корпоративном портале."""
        content = await self._corportal.check_form_status(email)
        if content == "":
            return
        if isinstance(content, str):
            content = json.loads(content)
        self._validate(content)
        return content.get("data")

    async def get_commercial_terms_rule(self):
        try:
            data = await engine.find(CommercialTermsRule)
        except Exception as e:
            raise FormSupplierException(f"Ошибка при получении правил коммерческих условий {e}")
        return CommercialTermsRuleData.many_from_odm(data)

    async def get_providers_edo(self):
        try:
            data = await engine.find(ProviderEDO)
            if len(data) == 0:
                data = [
                    ProviderEDO(name="Бифит (Бифит ЭДО)", code="Бифит (Бифит ЭДО)"),
                    ProviderEDO(name="ДИРЕКТУМ (Synerdocs)", code="ДИРЕКТУМ (Synerdocs)"),
                    ProviderEDO(name="ИнфоТеКС Интернет Траст (ViPNet)", code="ИнфоТеКС Интернет Траст (ViPNet)"),
                    ProviderEDO(name="Калуга-Астрал (Астрал Отчет)", code="Калуга-Астрал (Астрал Отчет)"),
                    ProviderEDO(name="Контур.Диадок", code="Контур.Диадок"),
                    ProviderEDO(name="КРИПТЭКС (Signatura)", code="КРИПТЭКС (Signatura)"),
                    ProviderEDO(
                        name="Национальный удостоверяющий центр (СТЭК)", code="Национальный удостоверяющий центр (СТЭК)"
                    ),
                    ProviderEDO(name="НИИАС(НИИАС)", code="НИИАС(НИИАС)"),
                    ProviderEDO(name="НТЦ СТЭК (СТЭК)", code="НТЦ СТЭК (СТЭК)"),
                    ProviderEDO(name="Оператор-ЦРПТ (ЭДО Лайт)", code="Оператор-ЦРПТ (ЭДО Лайт)"),
                    ProviderEDO(
                        name="Петер-Сервис Спецтехнологии (ЭДО.ПОТОК)", code="Петер-Сервис Спецтехнологии (ЭДО.ПОТОК)"
                    ),
                    ProviderEDO(name="Платформа ЭДО (Эвотор ОФД)", code="Платформа ЭДО (Эвотор ОФД)"),
                    ProviderEDO(name="Русь-Телеком (Фельдъегерь: ЭДО)", code="Русь-Телеком (Фельдъегерь: ЭДО)"),
                    ProviderEDO(
                        name="СберКорус (Сферакурьер (ранее КОРУС Консалтинг)",
                        code="СберКорус (Сферакурьер (ранее КОРУС Консалтинг)",
                    ),
                    ProviderEDO(name="Сервионика (i-Конто)", code="Сервионика (i-Конто)"),
                    ProviderEDO(name="СИСЛИНК (DOCLINK)", code="СИСЛИНК (DOCLINK)"),
                    ProviderEDO(name="Такском (Файлер)", code="Такском (Файлер)"),
                    ProviderEDO(name="ТаксНет (Транскрипт)", code="ТаксНет (Транскрипт)"),
                    ProviderEDO(name="Тензор (СБИС)", code="Тензор (СБИС)"),
                    ProviderEDO(name="ТЭК-Торг (ЭДО ТЭК-Торг)", code="ТЭК-Торг (ЭДО ТЭК-Торг)"),
                    ProviderEDO(name="УЦ ГИС (Транскрипт)", code="УЦ ГИС (Транскрипт)"),
                    ProviderEDO(name="Финтендер-Крипто (Fintender-EDS)", code="Финтендер-Крипто (Fintender-EDS)"),
                    ProviderEDO(name="ФораПром (LeraData)", code="ФораПром (LeraData)"),
                    ProviderEDO(name="Эдисофт (Edisoft)", code="Эдисофт (Edisoft)"),
                    ProviderEDO(name="Э-Ком (Docrobot)", code="Э-Ком (Docrobot)"),
                    ProviderEDO(
                        name="Электронный Экспресс (Гарант) (ЭДО ЭП)", code="Электронный Экспресс (Гарант) (ЭДО ЭП)"
                    ),
                    ProviderEDO(name="ЭТП ГПБ (Система ЭДО ЭТП ГПБ)", code="ЭТП ГПБ (Система ЭДО ЭТП ГПБ)"),
                ]
                await engine.save_all(data)
        except Exception as e:
            raise FormSupplierException(f"Ошибка при получении провайдеров ЭДО {e}")

        return ProviderEDOData.many_from_odm(data)

    async def get_standard_forms(self):
        data = await engine.find(StandardFormContract)
        return StandardFormContractData.many_from_odm(data) if data else []

    async def diadoc_get_counteragents(self, query):
        data = await self._diadoc.get_my_counteragents(query)

        results = []
        for contr in data.get("Counteragents", []):
            if "Organization" not in contr:
                continue

            org = contr["Organization"]

            if "Boxes" not in org or len(org["Boxes"]) == 0:
                continue

            try:
                status = DiaDocStatuses(contr["CurrentStatus"])
            except ValueError:
                status = DiaDocStatuses.UNKNOWN

            box = org["Boxes"][0]
            results.append(
                {
                    "box_id": box["BoxId"],
                    "title": box["Title"],
                    "fns_participant_id": org["FnsParticipantId"],
                    "status": contr["CurrentStatus"],
                    "message": status.message,
                    "error": status.error,
                }
            )
        return results

    async def get_transport_cities(self):
        data = await self._idoc.get_transport_cities()
        return data


@dataclasses.dataclass
class AbstractRedisCacheService(abc.ABC):

    @abc.abstractmethod
    async def get_transport_cities(self) -> List[Dict] | None:
        pass

    @abc.abstractmethod
    async def set_transport_cities(self, transport_cities: List[Dict]):
        pass


@dataclasses.dataclass
class RedisCacheService(AbstractRedisCacheService):
    """Класс redis кэша"""

    def __init__(self, cache, expires_in: int):
        self.cache = cache
        self.expires_in = expires_in
        self._key = "lkp:transport_cities"

    async def get_transport_cities(self) -> List[Dict] | None:
        try:
            transport_cities_raw = await self.cache.redis.get(self._key)
        except aioredis.exceptions.ConnectionError as e:
            logger.error(f"Ошибка при подключении к Redis при получении доступов: {e}")
            return None
        except Exception as e:
            logger.error(f"Ошибка при получении доступов из Redis: {e}")
            return None
        return json.loads(transport_cities_raw) if transport_cities_raw else None

    async def set_transport_cities(self, transport_cities: List[Dict]):
        try:
            data = json.dumps(transport_cities, default=pydantic_encoder)
            await self.cache.redis.setex(self._key, self.expires_in, data)
        except aioredis.exceptions.ConnectionError as e:
            logger.error(f"Ошибка при подключении к Redis при записи доступов: {e}")
            return
        except Exception as e:
            logger.error(f"Ошибка при записи доступов в Redis: {e}")
            return


@dataclasses.dataclass
class AbstractUpdateFormStatusService(abc.ABC):
    kafka: AbstractKafka
    notifications: AbstractNotifications

    @abc.abstractmethod
    async def update_status_from_kafka(self):
        """Импортировать статусы анкет из Kafka"""

    @abc.abstractmethod
    async def update_form_status(self, message: FormStatusKafkaMessageData):
        """Обновить статус конкретной анкеты"""


@dataclasses.dataclass
class UpdateFormStatusService(BaseService, AbstractUpdateFormStatusService):
    """Сервис для импорта статуса анкет из Kafka"""

    async def update_status_from_kafka(self):
        async for message in self.kafka.get_messages():
            try:
                await self.update_form_status(message)
            except FormSupplierException as e:
                self.app_logger.logger.error(e)

    async def update_form_status(self, message: FormStatusKafkaMessageData):
        form = await engine.find_one(FormSupplier, FormSupplier.offer_id == str(message.Offer_id))
        if form is None:
            raise FormSupplierException(f"Анкета не найдена по offer_id={message.Offer_id}")

        if message.Status == form.status:
            self.app_logger.logger.info("Статус анкеты совпадает, пропускаю")
            return

        error = None
        if message.Error is not None:
            error = ".\n".join(message.Error)

        # обновляем статус
        status_name = FormSupplierStatuses(message.Status).status_name
        form.status = message.Status
        form.updated_at = datetime.now()

        # Устанавливаем sent_at если статус SENT и выше, и sent_at еще не установлен
        if message.Status in ("2", "3", "4", "5", "6", "7", "8") and form.sent_at is None:
            form.sent_at = datetime.now()
            logger.info(f"Установлен sent_at для анкеты: form_id={form.id}, status={message.Status}")

        await engine.save(form)

        # запись истории
        model_history = FormSupplierHistory(form_id=str(form.id), status=form.status, message=error)
        await engine.save(model_history)

        # уведомление
        msg = f'Анкета в статусе "{status_name}".'
        if error is not None and error != "":
            msg = f"{msg}\n{error}"
        notification = NotificationCreateBody(message=msg, title="Анкета поставщика", url="/questionnaire")
        await self.notifications.create_notification(form.user_login, notification)


@dataclasses.dataclass
class AbstractRemoveOldFormsService(abc.ABC):
    notifications: AbstractNotifications

    @abc.abstractmethod
    async def remove_outdated_forms(self):
        """Удаление старых анкет"""


@dataclasses.dataclass
class RemoveOldFormsService(BaseService, AbstractRemoveOldFormsService):
    """Сервис для очистки старых анкет"""

    async def remove_outdated_forms(self):
        for form in await engine.find(
            FormSupplier,
            FormSupplier.status.in_([FormSupplierStatuses.REJECTED.value, FormSupplierStatuses.REVIEW_FAILED.value]),
        ):
            form_history = await engine.find_one(
                FormSupplierHistory,
                FormSupplierHistory.form_id == str(form.id),
                sort=FormSupplierHistory.created_at.desc(),
            )
            # FIXME-021: Проверка form_history на None для корректной обработки форм без истории
            if form_history is None:
                # Если нет истории, пропускаем форму (не можем определить возраст)
                continue

            # не старше 90 дней
            if form_history.created_at > datetime.now() - timedelta(days=90):
                continue

            # удаляем историю статусов анкеты
            for form_history in await engine.find(FormSupplierHistory, FormSupplierHistory.form_id == str(form.id)):
                await engine.delete(form_history)

            # создаем уведомление пользователю
            notification = NotificationCreateBody(
                message="Прошел период 90 дней, мы можете повторно заполнить анкету",
                title="Анкета поставщика",
                url="/questionnaire",
            )
            await self.notifications.create_notification(form.user_login, notification)

            # удаляем анкету
            await engine.delete(form)
