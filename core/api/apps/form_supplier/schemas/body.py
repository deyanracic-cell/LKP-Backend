from datetime import datetime
from typing import List, Optional, Union

from fastapi import File, Form, UploadFile
from odmantic import ObjectId
from pydantic import BaseModel, Field

from core.api.apps.form_supplier.schemas.data import DiaDocCounteragentData, FileUploadData, FormStatusCorportal
from core.base.schemas.core import BaseModelSchema
from core.base.schemas.odm.core import BaseModelSchemaODM


class FormSupplierFileAdd(BaseModel):
    file: UploadFile = File(...)
    user_id: str = (Form(..., alias="userId"),)
    code_file: str = (Form(..., alias="codeFile"),)
    form_id: str = (Form(..., alias="formId"),)
    supplier_id: Optional[str] = (Form(..., alias="supplierId"),)


class AlcoTable(BaseModelSchemaODM):
    adr: str = Field(description="Адрес")
    kpp: str = Field(description="КПП ОП")
    square: str = Field(description="Площадь")


class WaresGroup(BaseModelSchemaODM):
    wares_food: str = Field(description="Направление", alias="waresFood")
    group_type: int = Field(description="Группа", alias="groupType")
    segment_type: str = Field(description="Сегменты", alias="segmentType")
    brands: Optional[str] = Field(None, description="Торговые марки")
    status: str = Field(description="Статус в отношении категории или ТМ")
    priority: bool = Field(description="Приоритетный сегмент в КП")
    segments: Optional[List[str]] = Field(None, description="номера сегментов из 1с")


class SchemeTable(BaseModelSchemaODM):
    where: str = Field(description="Куда")
    way: str = Field(description="Способ отправки грузов")
    cond: str = Field(description="Условия отправки грузов")
    min: Optional[str] = Field(None, description="Мин. партия отгрузки: в руб./или в транс.ед.")
    percent: Optional[str] = Field(None, description="% трансп. затрат от суммы отгрузки")
    days: str = Field(description="Срок транспортировки груза, дней")


class ContactOfProviderTable(BaseModelSchemaODM):
    producer: str = Field(description="Производитель")
    segment: str = Field(description="Сегменты")
    city: str = Field(description="Города")
    fio: str = Field(description="ФИО, должность")
    email: str = Field(description="Эл.адрес")
    phone: str = Field(description="Телефон")
    time_range: Optional[List[str]] = Field(None, description="", alias="timeRange")


class Employee(BaseModelSchemaODM):
    code: str = Field(description="Код корпортала")
    post: Optional[str] = Field(description="Роль")
    job: Optional[str] = Field(description="Должность")
    fio: Optional[str] = Field(description="Фио")
    phone: Optional[str] = Field(description="Телефон")
    email: Optional[str] = Field(description="Эл.почта")


class FormSupplierFirstStep(BaseModelSchemaODM):
    ogrn: str = Field(description="ОГРН")
    kpp: Optional[str] = Field(None, description="КПП")
    inn: str = Field(description="ИНН")
    full_name: str = Field(description="Полное наименование", alias="fullName")
    short_name: str = Field(description="Сокращенное наименование", alias="shortName")
    type: str = Field(description="Вид поставщика")
    holding_name: Optional[str] = Field(
        None, description="Наименование холдинга (если поставщик входит в холдинг)", alias="holdingName"
    )
    previous_name: Optional[str] = Field(None, description="Предыдущее название поставщика", alias="previousName")
    okpo: str = Field(description="ОКПО")
    nds: bool = Field(description="Плательщик НДС")
    tax_way: Optional[str] = Field(description="Система налогообложения", alias="taxWay")
    company_created_date: Optional[str] = Field(None, description="Дата создания компании", alias="companyCreatedDate")
    jur_addr: str = Field(description="Юр. адрес (адрес регистрации)", alias="jurAddr")
    office_addr: str = Field(description="Фактическое местонахождение офиса", alias="officeAddr")
    post_addr: str = Field(description="Почтовый адрес", alias="postAddr")
    site: Optional[str] = Field(None, description="Сайт компании")
    main_current_account: str = Field(description="Основной расчетный счет", alias="mainCurrentAccount")
    correspondent_account: str = Field(description="Корреспондентский счет", alias="correspondentAccount")
    bank: str = Field(description="Банк")
    bik: str = Field(description="БИК")
    additional_current_account: Optional[str] = Field(
        None, description="Дополнительный расчетный счет", alias="additionalCurrentAccount"
    )
    additional_bank: Optional[str] = Field(None, description="Дополнительый Банк", alias="additionalBank")
    additional_bik: Optional[str] = Field(None, description="Дополнительный БИК", alias="additionalBik")
    position_manager: str = Field(description="Должность РУководителя", alias="positionManager")
    fio_manager: str = Field(description="ФИО РУководителя", alias="fioManager")
    document_manager: str = Field(description="Действует на основании", alias="documentManager")
    fio_chief_accountant: str = Field(description="ФИО Главного бухгалтера", alias="fioChiefAccountant")
    position_vice_manager: Optional[str] = Field(None, description="Должность заместителя", alias="positionViceManager")
    fio_vice_manager: Optional[str] = Field(None, description="ФИО заместителя", alias="fioViceManager")
    document_vice_manager: Optional[str] = Field(
        None, description="Действует на основании", alias="documentViceManager"
    )
    date_begin_dover: Optional[str] = Field(None, description="дата доверенности", alias="dateBeginDover")
    employees: Optional[List[Employee]] = Field(description="Данные сотрудников")
    alco_is: bool = Field(description="Наличие алкогольной лицензии", alias="alcoIs")
    alco_licensing_series: Optional[str] = Field(
        None, description="Серия алкогольной лицензии", alias="alcoLicensingSeries"
    )
    alco_licensing_number: Optional[str] = Field(
        None, description="Номер алкогольной лицензии", alias="alcoLicensingNumber"
    )
    alco_licensing_auth: Optional[str] = Field(None, description="Лицензионный орган", alias="alcoLicensingAuth")
    alco_date_range: Optional[List[str]] = Field(
        None, description="Период действия алкогольной лицензии", alias="alcoDateRange"
    )
    alco_table: Optional[List[AlcoTable]] = Field(description="подразделения, указанные в лицензии", alias="alcoTable")
    wares_groups: Optional[List[WaresGroup]] = Field(description="Группы товаров", alias="waresGroups")
    # contact_of_provider_table: Optional[List[ContactOfProviderTable]] = Field(
    #     description="Контактные данные для размещения заказов", alias='contactOfProviderTable')
    # scheme_table: Optional[List[SchemeTable]] = Field(
    #     description="транспортная схема поставок в города присутствия магазинов", alias='schemeTable')
    commercial_offer: str = Field(
        description="Вид коммерческого предложения * (Статус договора)", alias="commercialOffer"
    )
    barcode_possibility: bool = Field(
        description="Наличие возможности печати маркировочных ярлыков с указанием штрих-кодов",
        alias="barcodePossibility",
    )
    mercury_guid: Optional[str] = Field(None, description="GUID оставщика в базе Меркурий", alias="mercuryGuid")
    stm: bool = Field(description="Возможность производства товаров под Собственной торговой маркой")
    edi: bool = Field(description="Возможность электронного обмена документами в системе EDI")
    # free_delivery: str = Field(description="Бесплатная доставка поставщика до", alias='freeDelivery')
    # delivery_city: str = Field(description="Указать в каком городе", alias='deliveryCity')
    # pallets_return: bool = Field(description="Являются ли поддоны возвратной тарой", alias='palletsReturn')
    # pallet: bool = Field(description="Осуществляется ли поставщиком доставка товара на поддонах? ")
    # temperature: str = Field(description="Рекомендуемый температурный режим для грузов")
    # temperature_detail: Optional[str] = Field(description="Укажите режим хранения и для каких видов товаров",
    #                                           alias='temperatureDetail')
    personal_agree: bool = Field(description="СОГЛАСИЕ на обработку своих персональных данных", alias="personalAgree")
    format: List[str] = Field(
        description="Формат торговой сети для поставок (Суперсторы «Самбери, супермаркеты «Самбери /Spar», "
        "дискаунтеры «Близкий», минимаркеты «Раз-Два».)"
    )
    edo: bool = Field(description="Подтверждаю возможность работы с юридически значимыми документами по ЭДО")
    # provider_edo: Optional[str] = Field(None, description="Провайдер EDI/ЭДО", alias='providerEdo')
    # id_edo: Optional[str] = Field(None, description="ID в системе ЭДО", alias='idEdo')
    diadoc_counteragents: Optional[DiaDocCounteragentData] = Field(
        None, description="данные diadoc", alias="diadocCounteragents"
    )
    document_manager_number: Optional[str] = Field(
        None,
        description="Номер действующего на основании документа руководителя организации",
        alias="documentManagerNumber",
    )
    date_begin: Optional[str] = Field(
        None, description="Дата действующего на основании документа руководителя организации", alias="dateBegin"
    )
    document_vice_manager_number: Optional[str] = Field(
        None,
        description="Номер действующего на основании документа уполномоченного лица",
        alias="documentViceManagerNumber",
    )


class FormSupplierSecondStep(BaseModelSchemaODM):
    scheme_table: Optional[List[SchemeTable]] = Field(
        description="транспортная схема поставок в города присутствия магазинов", alias="schemeTable"
    )
    contact_of_provider_table: Optional[List[ContactOfProviderTable]] = Field(
        description="Контактные данные для размещения заказов", alias="contactOfProviderTable"
    )
    free_delivery: int = Field(description="Бесплатная доставка поставщика до", alias="freeDelivery")
    delivery_city: Optional[str] = Field(None, description="Указать в каком городе", alias="deliveryCity")
    pallets_return: bool = Field(description="Являются ли поддоны возвратной тарой", alias="palletsReturn")
    pallet: bool = Field(description="Осуществляется ли поставщиком доставка товара на поддонах? ")
    temperature: int = Field(description="Рекомендуемый температурный режим для грузов")
    temperature_detail: Optional[str] = Field(
        None, description="Укажите режим хранения и для каких видов товаров", alias="temperatureDetail"
    )
    signing_standard_form: bool = Field(
        description="Подтвердить согласие на подписание типовой формы договора поставки Покупателя",
        alias="signingStandardForm",
    )


class FormSupplierThirdStep(BaseModelSchemaODM):
    deferment_of_payment: float = Field(
        description="Планируемая стартовая отсрочка платежа", alias="deferment_of_payment"
    )
    transfer_of_ownership: str = Field(description="Переход права собственности", alias="transfer_of_ownership")
    goods: float = Field(description="Штраф за недопоставку, % от суммы недопоставленного товара", alias="goods")
    promo: float = Field(description="Штраф за недопоставку на промо", alias="promo")
    service_for_orders: float = Field(
        description="Согласованный уровень сервиса по заказам", alias="service_for_orders"
    )
    payment_premiums: float = Field(
        description="Штраф за нарушение поставщиком сроков выплаты согласованных Сторонами премий и услуг",
        alias="payment_premiums",
    )
    payment_goods: float = Field(
        description="Штраф за нарушение Покупателем сроков оплаты за товар", alias="payment_goods"
    )
    shipment_alco: float = Field(
        description="Штраф за не уведомление Покупателя об отгрузке алкогольной продукции", alias="shipment_alco"
    )
    alco_warehouse: float = Field(
        description="Штраф за не уведомление или просрочку уведомления о складе алкогольной продукции",
        alias="alco_warehouse",
    )
    loaded_pallet: float = Field(
        description="Штраф в случае нарушения условий поставлять товары, загруженными на поддон",
        alias="loaded_pallet",
    )
    wrong_data_supplier: float = Field(
        description="Штраф за недостоверные данные в карточке Поставщика", alias="wrong_data_supplier"
    )
    wrong_data_goods: float = Field(
        description="Штраф за недостоверные данные в карточке товара", alias="wrong_data_goods"
    )
    forgery_goods: float = Field(description="Штраф за подлог товара", alias="forgery_goods")
    price_fixing_period: float = Field(
        description="Сроки по договору поставки. Период фиксирования цен", alias="price_fixing_period"
    )
    period_changes_goods: float = Field(
        description="Период уведомления об изменении ассортимента поставляемой продукции", alias="period_changes_goods"
    )
    period_termination_contract: float = Field(
        description="Период уведомления о расторжении договора Поставщиком", alias="period_termination_contract"
    )


class FormSupplierFourthStep(BaseModelSchemaODM):
    file_list: Optional[List[FileUploadData]] = Field(
        description="Список файлов прикрепленных к анкете", alias="fileList"
    )


class FormSupplierBody(BaseModelSchemaODM):
    # пробовала наследовать от FormSupplier, но ошибка при преобразовании
    id: Optional[Union[str, ObjectId]] = Field(None, description="Идентификатор анкеты", alias="formId")
    user_login: str = Field(description="Идентификатор/логин пользователя", alias="userLogin")
    current_supplier: Optional[str] = Field(None, description="Поставщик", alias="currentSupplier")
    customer: Optional[Union[str, ObjectId]] = Field(None, description="Ссылка на контрагента", alias="customer")
    status: str = Field(description="Статус анкеты")
    created_at: Optional[datetime] = Field(None, description="Дата создания анкеты", alias="createdAt")
    updated_at: Optional[datetime] = Field(None, description="Дата последнего обновления анкеты", alias="updatedAt")
    sent_at: Optional[datetime] = Field(None, description="Дата отправки анкеты на проверку", alias="sentAt")
    first_step: Optional[FormSupplierFirstStep] = Field(description="данные первого шага", alias="firstStep")
    second_step: Optional[FormSupplierSecondStep] = Field(
        default=None, description="данные второго шага. Технические условия сотрудничества", alias="secondStep"
    )
    third_step: Optional[FormSupplierThirdStep] = Field(
        default=None, description="данные 3 шага. Коммерческие условия", alias="thirdStep"
    )
    fourth_step: Optional[FormSupplierFourthStep] = Field(
        default=None, description="данные 4 шага. Дополнительные документы", alias="fourthStep"
    )


class FormSupplierActiveData(BaseModelSchema):
    corportal_data: Optional[FormStatusCorportal] = Field(
        title="данные по статусам с корпортала", alias="corportalData"
    )
    form_data: Optional[FormSupplierBody] = Field(title="сохраненная анкета", alias="formData")
    status_name: Optional[str] = Field(default=None, description="Название статуса анкеты", alias="statusName")


class FormSupplierEditRequest(BaseModelSchema):
    """Схема запроса для поиска анкеты по ИНН и наименованию"""

    email: str = Field(None, description="Email пользователя")
    inn: str = Field(None, description="ИНН компании")
    name: str = Field(None, description="Наименование компании")
