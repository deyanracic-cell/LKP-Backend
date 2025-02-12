import abc
import dataclasses
import json
import os
import shutil
import uuid
from datetime import datetime, timedelta
from typing import List, Optional

from dadata import Dadata
from odmantic import ObjectId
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
    TransportCity,
    ValueLabelData,
)
from core.api.apps.form_supplier.schemas.messages import FormStatusKafkaMessageData
from core.api.apps.notifications.schemas.body import NotificationCreateBody
from core.api.apps.notifications.service_v1 import AbstractNotifications
from core.base.data import ObjectData
from core.srv.api.diadoc import Diadoc
from core.srv.config import DADATA_COUNT_RES, DOCS_DIR, DOCS_URL, LKP_1C_URL, LKP_CORPORTAL_URL, TOKEN_DADATA
from core.srv.db.mongodb import engine
from core.srv.func.func import keys_to_camelcase
from core.srv.services.client_1c.services.client_1c import AbstractClient1c, MethodResult
from core.srv.services.core.services import BaseService
from core.srv.services.kafka.services import AbstractKafka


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

    def __init__(self, client1c_container, client_corportal_container):
        self.__client1C = client1c_container.service()
        self.__client_corportal = client_corportal_container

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
                if contact.time_range is not None:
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
        abs_url = os.environ["SERVER_URL"] + rel_url

        file_path = os.path.join(DOCS_DIR, filename)
        return {"abs_url": abs_url, "file_path": file_path}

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
            filename = str(uuid.uuid4()) + "." + file.content_type.split("/")[-1]
            path_user = self._path(filename_user)
            path = self._path(filename)

            # https://stackoverflow.com/questions/65342833/fastapi-uploadfile-is-slow-compared-to-flask/70667530#70667530
            fd = open(path.get("file_path"), "wb")
            await run_in_threadpool(shutil.copyfileobj, file.file, fd)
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
        except Exception:
            raise FormSupplierException(f"Ошибка при загрузке файла {file.filename}")
        finally:
            if "fd" in locals():
                await run_in_threadpool(fd.close)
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
            data = body.dict()
            data["date"] = datetime.now()
            del data["id"]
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
            await engine.save(model_form)
            if not id:
                # сохранить созданую анкету в историю
                model_history = FormSupplierHistory(form_id=str(model_form.id), status=model_form.status)
                await engine.save(model_history)

            data = model_form.model_dump()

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

    async def save_form_corportal(self, body):
        # TODO убрать тест
        url = f"{LKP_CORPORTAL_URL}api/test/formSupplier.php"
        data = keys_to_camelcase(body.dict())

        # diadoc
        diadoc_contrs = data["firstStep"].pop("diadocCounteragents")
        data["firstStep"]["BoxId"] = None if diadoc_contrs is None else diadoc_contrs["boxId"]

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

            if len(data) == 0:
                data = [
                    CommercialTermsRule(
                        name="defermentOfPayment",
                        title="Планируемая стартовая отсрочка платежа, дней",
                        min=0,
                        max=1000,
                    ),
                    CommercialTermsRule(
                        name="underSupplyGoods",
                        title="Штраф за недопоставку, % от суммы недопоставленного товара",
                        min=0,
                        max=40,
                        initial_value=15,
                        typical_condition_min=10,
                        typical_condition_max=30,
                    ),
                    CommercialTermsRule(
                        name="underSupplyPromo",
                        title="Штраф за недопоставку на промо, % от суммы недопоставленного товара",
                        min=0,
                        max=50,
                        initial_value=30,
                        typical_condition_min=15,
                        typical_condition_max=50,
                    ),
                    CommercialTermsRule(
                        name="serviceForOrders",
                        title="Согласованный уровень сервиса по заказам, %» ",
                        min=0,
                        max=100,
                        initial_value=98,
                        typical_condition_min=96,
                        typical_condition_max=100,
                    ),
                    CommercialTermsRule(
                        name="penaltyPaymentPremiums",
                        title=(
                            "Штраф за нарушение поставщиком сроков выплаты согласованных Сторонами премий и услуг, "
                            "% от суммы задолженности за каждый день просрочки"
                        ),
                        min=0,
                        max=5,
                        initial_value=0.1,
                        typical_condition_min=0.01,
                        typical_condition_max=5,
                    ),
                    CommercialTermsRule(
                        name="penaltyPaymentGoods",
                        title=(
                            "Штраф за нарушение Покупателем сроков оплаты за товар, % от суммы задолженности за "
                            "каждый день просрочки"
                        ),
                        min=0,
                        max=5,
                        initial_value=0.1,
                        typical_condition_min=0.01,
                        typical_condition_max=0.01,
                    ),
                    CommercialTermsRule(
                        name="penaltyShipmentAlco",
                        title=(
                            "Штраф за не уведомление Покупателя об отгрузке алкогольной продукции, рублей за каждый "
                            "случай нарушения"
                        ),
                        min=500,
                        max=20000,
                        initial_value=10000,
                        typical_condition_min=500,
                        typical_condition_max=20000,
                    ),
                    CommercialTermsRule(
                        name="penaltyAlcoWarehouse",
                        title=(
                            "Штраф за не уведомление или просрочку уведомления о складе алкогольной продукции, "
                            "рублей за каждый случай нарушения"
                        ),
                        min=0,
                        max=30,
                        typical_condition_min=0,
                        typical_condition_max=30,
                    ),
                    CommercialTermsRule(
                        name="penaltyLoadedPallet",
                        title=(
                            "Штраф в случае нарушения условий поставлять товары, загруженными на поддоны, рублей "
                            "за каждый случай нарушения"
                        ),
                        min=0,
                        max=20000,
                        initial_value=10000,
                        typical_condition_min=1000,
                        typical_condition_max=20000,
                    ),
                    CommercialTermsRule(
                        name="penaltyWrongDataSupplier",
                        title="Штраф за недостоверные данные в карточке Поставщика, рублей за каждый случай нарушения",
                        min=0,
                        max=20000,
                        initial_value=10000,
                        typical_condition_min=10000,
                        typical_condition_max=20000,
                    ),
                    CommercialTermsRule(
                        name="penaltyWrongDataGoods",
                        title="Штраф за недостоверные данные в карточке товара, рублей за каждый случай нарушения",
                        min=0,
                        max=20000,
                        initial_value=10000,
                        typical_condition_min=10000,
                        typical_condition_max=20000,
                    ),
                    CommercialTermsRule(
                        name="penaltyForgeryGoods",
                        title="Штраф за подлог товара, % от общего годового объема закупа товара",
                        min=0,
                        max=3,
                        initial_value=0,
                        typical_condition_min=0,
                        typical_condition_max=3,
                    ),
                    CommercialTermsRule(
                        name="priceFixingPeriod",
                        title="Сроки по договору поставки. Период фиксирования цен, календ.дней",
                        min=0,
                        max=90,
                        typical_condition_min=30,
                        typical_condition_max=90,
                    ),
                    CommercialTermsRule(
                        name="periodChangesGoodsFood",
                        title="Период уведомления об изменении ассортимента поставляемой продукции FOOD, календ.дней",
                        min=0,
                        max=90,
                        typical_condition_min=30,
                        typical_condition_max=90,
                    ),
                    CommercialTermsRule(
                        name="periodChangesGoodsNonFood",
                        title=(
                            "Период уведомления об изменении ассортимента поставляемой продукции NONFOOD, "
                            "календ.дней"
                        ),
                        min=0,
                        max=90,
                        typical_condition_min=60,
                        typical_condition_max=90,
                    ),
                    CommercialTermsRule(
                        name="periodTerminationContract",
                        title="Период уведомления о расторжении договора Поставщиком, календ.дней",
                        min=0,
                        max=90,
                        typical_condition_min=30,
                        typical_condition_max=90,
                    ),
                ]
                await engine.save_all(data)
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
        data = [
            {
                "value": "Амурская область",
                "id": "000000021",
                "is_rc": False,
            },
            {
                "value": "Арсеньев",
                "id": "000000016",
                "is_rc": False,
            },
            {
                "value": "Белогорск",
                "id": "000000012",
                "is_rc": False,
            },
            {
                "value": "Биробиджан",
                "id": "000000003",
                "is_rc": False,
            },
            {
                "value": "Благовещенск",
                "id": "000000010",
                "is_rc": False,
            },
            {
                "value": "Владивосток",
                "id": "000000005",
                "is_rc": False,
            },
            {
                "value": "Дальнегорск",
                "id": "000000018",
                "is_rc": False,
            },
            {
                "value": "До РЦ Артем",
                "id": "000000007",
                "is_rc": True,
            },
            {
                "value": "До РЦ Хабаровск",
                "id": "000000001",
                "is_rc": True,
            },
            {
                "value": "Еврейская автономная область",
                "id": "000000022",
                "is_rc": False,
            },
            {
                "value": "Комсомольск-на-Амуре",
                "id": "000000004",
                "is_rc": False,
            },
            {
                "value": "Лучегорск",
                "id": "000000019",
                "is_rc": False,
            },
            {
                "value": "Находка",
                "id": "000000008",
                "is_rc": False,
            },
            {
                "value": "Приморский край",
                "id": "000000015",
                "is_rc": False,
            },
            {
                "value": "Сахалин",
                "id": "000000014",
                "is_rc": False,
            },
            {
                "value": "Свободный",
                "id": "000000020",
                "is_rc": False,
            },
            {
                "value": "Советская Гавань",
                "id": "000000017",
                "is_rc": False,
            },
            {
                "value": "Уссурийск",
                "id": "000000006",
                "is_rc": False,
            },
            {
                "value": "Фокино",
                "id": "000000011",
                "is_rc": False,
            },
            {
                "value": "Хабаровск",
                "id": "000000002",
                "is_rc": False,
            },
            {
                "value": "Хабаровский край",
                "id": "000000023",
                "is_rc": False,
            },
        ]

        return [TransportCity(**city) for city in data]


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
