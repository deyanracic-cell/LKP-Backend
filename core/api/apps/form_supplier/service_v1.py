import abc
import dataclasses
import json
import os
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import aioredis
from dadata import Dadata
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
from core.srv.api.diadoc import Diadoc
from core.srv.api.idoc_1c import Idoc1C
from core.srv.config import DADATA_COUNT_RES, DOCS_DIR, DOCS_URL, LKP_1C_URL, LKP_CORPORTAL_URL, TOKEN_DADATA
from core.srv.db.mongodb import engine
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult
from core.srv.services.core.services import BaseService
from core.srv.services.kafka.services import AbstractKafka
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

    def __init__(self, client1c_container, client_corportal_container, documents_container=None):
        self.__client1C = client1c_container.service()
        self.__client_corportal = client_corportal_container
        self.__document_code_mapping_service = None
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

    def _repair_form(self, form: FormSupplier):
        # Временный метод, исправить неверно сохраненные старые данные в анкете
        if form.second_step is not None and form.second_step.contact_of_provider_table is not None:
            for contact in form.second_step.contact_of_provider_table:
                if contact.time_range is not None and len(contact.time_range) > 0:
                    # try to replace time range to proper format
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

    @staticmethod
    def _path(filename):
        rel_url = "/".join((DOCS_URL, filename))
        abs_url = settings.SERVER_URL + rel_url

        file_path = os.path.join(DOCS_DIR, filename)
        return {"abs_url": abs_url, "file_path": file_path}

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

    async def get_contacts(self):
        result = []
        for key in Contacts:
            result.append(contacts_to_result(key))
        return result

    async def get_transfer_of_ownership(self):
        result = []
        for key in TransferOfOwnership:
            result.append(transfer_of_ownership_to_result(key))
        return result

    async def get_cities(self):
        url = f"{LKP_1C_URL}core/cities"
        content = await self.__client1C.get(url, MethodResult.Data)
        self._validate(content)
        return content.get("data")

    async def get_formats(self):
        f"{LKP_1C_URL}core/formats"
        # content = await self.__client1C.get(url, MethodResult.Data)
        # self._validate(content)
        # return content.get('data')
        return [
            {"id": "суперсторы ", "value": "суперсторы "},
            {"id": "супермаркеты ", "value": "супермаркеты "},
            {"id": "дискаунтеры ", "value": "дискаунтеры "},
            {"id": "минимаркеты ", "value": "минимаркеты "},
        ]

    async def get_files(self):
        data = await engine.find(CommercialOfferFile)
        return FileData.many_from_odm(data) if data else []

    async def post_file(self, body):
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

            # https://stackoverflow.com/questions/65342833/fastapi-uploadfile-is-slow-compared-to-flask/70667530#70667530
            contents = await file.read()
            await run_in_threadpool(lambda: open(path.get("file_path"), "wb").write(contents))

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
            data.updated_at = datetime.now()

            await engine.save(data)
        except Exception as e:
            logger.error(f"Ошибка при загрузке файла {file.filename}: {e}")
            raise FormSupplierException(f"Ошибка при загрузке файла {file.filename}")
        finally:
            # Спозиционировать файл на начало для дальнейшего использования
            await file.seek(0)
            await file.close()

        # return FileUploadData(path=file_path)
        return file_model

    async def delete_file(self, form_id, id):
        try:
            data = await engine.find_one(FormSupplier, FormSupplier.id == ObjectId(form_id))
            if data is None:
                raise FormSupplierException("Анкета не найдена")

            file = list(filter(lambda x: x.id == ObjectId(id), data.fourth_step.file_list))[0]

            file_path = file.path_real
            if os.path.isfile(file_path):
                os.remove(file_path)
            # data.file_list = [item for item in data.file_list if item.id != ObjectId(id)]
            data.fourth_step = FormSupplierFourthStep(
                file_list=list(filter(lambda x: x.id != ObjectId(id), data.fourth_step.file_list))
            )
            data.updated_at = datetime.now()
            await engine.save(data)
        except Exception as e:
            raise FormSupplierException(f"Ошибка при удалении файла {e}")
        return True

    def can_edit_form(self, form):
        if form is None:
            return False
        try:
            return FormSupplierStatuses(form.status).can_edit
        except ValueError:
            return False

    async def registration_partner_steps(self, user: User, body: FormSupplierBody):
        try:
            id = body.id
            data = body.model_dump()
            current_time = datetime.now()

            # Устанавливаем временные метки
            if id:
                # При обновлении существующей анкеты
                data["updated_at"] = current_time
            else:
                # При создании новой анкеты
                data["created_at"] = current_time
                data["updated_at"] = current_time

            del data["id"]

            if id:
                data["id"] = ObjectId(id)
                model_form = await engine.find_one(FormSupplier, FormSupplier.id == ObjectId(id))
                if not model_form.user_login == user.login:
                    raise FormSupplierException("Нет прав на форму")

                if not self.can_edit_form(model_form):
                    raise FormSupplierException("Вы не можете редактировать в этом статусе")

                # Сохраняем оригинальный created_at для обновления существующей формы
                data["created_at"] = model_form.created_at

                model_form_data = FormSupplier(**data)
                self._repair_form(model_form_data)
                model_form.first_step = model_form_data.first_step
                if model_form_data.second_step:
                    model_form.second_step = model_form_data.second_step
                if model_form_data.third_step:
                    model_form.third_step = model_form_data.third_step
                if model_form_data.fourth_step:
                    model_form.fourth_step = model_form_data.fourth_step

                # Обновляем время последнего изменения
                model_form.updated_at = current_time

                # model_form = model_form.dict().update(data)
            else:
                # отменить предыдущие анкеты
                # TODO отменить все, не только активные?
                model_form = FormSupplier(**data)
                items = await engine.find(
                    FormSupplier, {"user_login": model_form.user_login, "status": FormSupplierStatuses.ACTIVE.value}
                )
                for item in items:
                    await engine.delete(item)
            res = await engine.save(model_form)
            if not id:
                # сохранить созданую анкету в историю
                model_history = FormSupplierHistory(form_id=str(model_form.id), status=model_form.status)
                await engine.save(model_history)

            if res:
                data["id"] = model_form.id

            # await engine.save(FormSupplier(**body.dict(by_alias=True)))
        except Exception as e:
            raise FormSupplierException(f"Ошибка при сохранении анкеты {e}")
        return data

    async def get_active_form(self, user_login, status):
        params = {"user_login": user_login}
        if status:
            params["status"] = status
        data = await engine.find_one(FormSupplier, params, FormSupplier.status != FormSupplierStatuses.DELETED.value)
        return data

    async def find_form_for_edit(self, email: str, inn: str, name: str) -> FormSupplierEditData:
        """
        Поиск анкеты по ИНН и наименованию для предоставления доступа к редактированию
        """

        # Поиск анкеты по ИНН и наименованию в первом шаге
        # query = {
        #     "first_step.inn": inn,
        #     "first_step.full_name": {"$regex": name, "$options": "i"},  # Поиск по части названия
        #     "status": {"$ne": FormSupplierStatuses.DELETED.value},
        #     "user_login": email,
        # }
        query = {}
        if email:
            query["user_login"] = email
        if inn:
            query["first_step.inn"] = inn
        if name:
            query["first_step.full_name"] = {"$regex": name, "$options": "i"}

        form = await engine.find_one(FormSupplier, query)

        if form is None:
            raise FormSupplierException("Анкета с указанными ИНН и наименованием не найдена")

        # # Проверяем связь через email - если в сотрудниках есть email
        # email_found = False
        # if form.first_step.employees:
        #     for employee in form.first_step.employees:
        #         if employee.email and employee.email.lower() == email.lower():
        #             email_found = True
        #             break

        # if not email_found:
        #     raise FormSupplierException("У вас нет прав доступа к данной анкете")

        # Определяем статус для получения status_name
        try:
            status_obj = FormSupplierStatuses(form.status)
            status_name = status_obj.status_name
        except ValueError:
            status_name = "Неизвестный статус"

        form_data = keys_to_camelcase(form.model_dump())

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
        # TODO убрать тест
        url = f"{LKP_CORPORTAL_URL}/api/lkp/formSupplier.php"
        body_dict = body.model_dump()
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
            try:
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
            except Exception as e:
                logger.error(f"Ошибка сопоставления кодов документов: {e}")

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

        content = await self.__client_corportal.post(url, data)
        self._validate(content)
        if not content.get("error") and body.id:
            # change status to sent
            form = await engine.find_one(FormSupplier, FormSupplier.id == ObjectId(body.id))
            offer_id = content.get("offer_id")
            if isinstance(offer_id, int):
                offer_id = str(offer_id)
            form.offer_id = offer_id
            form.status = FormSupplierStatuses.SENT.value
            form.sent_at = datetime.now()
            await engine.save(form)

        return True

    async def check_status_form_corportal(self, email):
        url = f"{LKP_CORPORTAL_URL}api/lkp/checkForm.php"
        params = {"email": email}
        content = await self.__client_corportal.get(url, MethodResult.Data, params=params)
        if content == "":
            return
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
        diadoc = Diadoc()

        data = diadoc.get_my_counteragents(query)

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
        idoc = Idoc1C()
        data = idoc.get_transport_cities()
        return data


@dataclasses.dataclass
class AbstractUpdateFormStatusService(abc.ABC):
    kafka: AbstractKafka
    notifications: AbstractNotifications

    @abc.abstractmethod
    async def update_status_from_kafka(self):
        """
        Импортировать историю заказов из ЛКП
        """

    @abc.abstractmethod
    async def update_form_status(self, message: FormStatusKafkaMessageData):
        """
        Импортировать историю заказов из ЛКП
        """


@dataclasses.dataclass
class UpdateFormStatusService(BaseService, AbstractUpdateFormStatusService):
    """
    Сервис для импорта статуса анкет из Kafka
    """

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
        # он должен быть в списке статусов
        status_name = FormSupplierStatuses(message.Status).status_name

        form.status = message.Status
        form.updated_at = datetime.now()

        # Устанавливаем sent_at если статус SENT и выше, и sent_at еще не установлен
        if message.Status in ("2", "3", "4", "5", "6", "7", "8") and form.sent_at is None:
            form.sent_at = datetime.now()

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
        """
        Удаление старых анкет
        """


@dataclasses.dataclass
class RemoveOldFormsService(BaseService, AbstractRemoveOldFormsService):
    """
    Сервис для очистки старых анкет
    """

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
