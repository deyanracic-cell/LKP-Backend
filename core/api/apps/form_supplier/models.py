import enum
from datetime import datetime
from typing import List, Optional

from odmantic import EmbeddedModel, Field, Model, ObjectId
from pydantic import BaseModel

from core.api.apps.form_supplier.schemas.data import DiaDocCounteragentData


class AttributedEnum(enum.Enum):
    def __new__(cls, *args, **kwds):
        # Use first argument of value
        obj = object.__new__(cls)
        obj._value_ = args[0]
        return obj


class CommercialOfferFile(Model):
    """
    Модель списка файлов коммерческого предложения
    """

    code: str
    title: str
    title_template: Optional[str] = ""
    link_template: Optional[str] = ""
    required: Optional[bool] = False


class StandardFormContract(Model):
    """
    Модель списка типовых форм договора
    """

    title: str
    segments: Optional[List[str]]
    link: str


class UploadFileFormSupplierHistory(Model):
    """
    Модель списка файлов сохраненных пользователем в анкете
    """

    code_file: str
    # form_id: str
    path_user: str
    file_user_name: str
    path_abs: str
    path_real: str
    # user_id: str
    # supplier_id: Optional[str]


class FormSupplierStatuses(AttributedEnum):
    def __init__(self, _, name, can_edit: bool = False):
        # ignore first argument
        self.can_edit = can_edit
        self.status_name = name

    # code, can_edit
    DELETED = "0", "DELETED"
    ACTIVE = "1", "Анкета на проверку не отправлена", True
    SENT = "2", "Ваше коммерческое предложение отправлено"
    REJECTED = "3", (
        "В рассмотрении коммерческого предложения отказано. "
        "Информация о причине отклонения направлена на Ваш электронный адрес"
    )
    REVIEW = "4", "Контрагент на проверке"
    HAS_ERROR = "5", "При проверке контрагента обнаружены ошибки", True
    REVIEW_FAILED = "6", "Проверка контрагента не пройдена"
    REVIEW_SUCCESS = "7", (
        "По коммерческому предложению составлен протокол коммерческих намерений, "
        "менеджер свяжется с Вами в ближайшее время для проведения переговоров "
        "и последующего заключения договора поставки"
    )
    CONTRACT_SIGNED = (
        "8",
        'Договор поставки заключен, можете пользоваться сервисами "Личного кабинета поставщика"',
        True,
    )


class DiaDocStatuses(AttributedEnum):
    def __init__(self, _, message: str = None):
        # ignore first argument
        self.message = message
        self.error = message is not None

    # code, can_edit
    UNKNOWN = "UnknownCounteragentStatus", "Данный ID не подходит для работы по ЭДО, обратитесь к вашему провайдеру"
    IS_MY = ("IsMyCounteragent",)
    INVITES_ME = ("InvitesMe",)
    INVITED_BY_ME = "IsInvitedByMe", 'Примите приглашение от ООО "ДВ Невада" для работы с вашим ЛК ЭДО'
    REJECTS_ME = "RejectsMe", 'Для работы по ЭДО, разблокируйте ООО "ДВ Невада" в вашем Личном кабинете провайдера ЭДО'
    REJECTED_BY_ME = ("IsRejectedByMe",)
    NOT_IN_LIST = "NotInCounteragentList", (
        'Вышлите приглашение на дружбу для ООО "ДВ Невада" в вашем ' "Личном кабинете провайдера ЭДО"
    )


class AlcoTable(EmbeddedModel):
    adr: str = Field(description="Адрес")
    kpp: str = Field(description="КПП ОП")
    square: str = Field(description="Площадь")


class WaresGroup(EmbeddedModel):
    wares_food: str = Field(description="Направление")
    group_type: int = Field(description="Группа")
    segment_type: str = Field(description="Сегменты")
    brands: Optional[str] = Field(None, description="Торговые марки")
    status: str = Field(description="Статус в отношении категории или ТМ")
    priority: bool = Field(description="Приоритетный сегмент в КП")
    segments: Optional[List[str]] = Field(description="номера сегментов из 1с")


class SchemeTable(EmbeddedModel):
    where: str = Field(description="Куда")
    way: str = Field(description="Способ отправки грузов")
    cond: str = Field(description="Условия отправки грузов")
    min: Optional[str] = Field(None, description="Мин. партия отгрузки: в руб./или в транс.ед.")
    percent: Optional[str] = Field(None, description="% трансп. затрат от суммы отгрузки")
    days: str = Field(description="Срок транспортировки груза, дней")


class ContactOfProviderTable(EmbeddedModel):
    producer: str = Field(description="Производитель")
    segment: str = Field(description="Сегменты")
    city: str = Field(description="Города")
    fio: str = Field(description="ФИО, должность")
    email: str = Field(description="Эл.адрес")
    phone: str = Field(description="Телефон")
    time_range: Optional[List[str]] = Field(None, description="")


class Employee(EmbeddedModel):
    code: str = Field(description="Код корпортала")
    post: Optional[str] = Field(description="Роль")
    job: Optional[str] = Field(description="Должность")
    fio: Optional[str] = Field(description="Фио")
    phone: Optional[str] = Field(description="Телефон")
    email: Optional[str] = Field(description="Эл.почта")


class FormSupplierFirstStep(EmbeddedModel):
    ogrn: str = Field(description="ОГРН")
    kpp: Optional[str] = Field(None, description="КПП")
    inn: str = Field(description="ИНН")
    full_name: str = Field(description="Полное наименование")
    short_name: str = Field(description="Сокращенное наименование")
    type: str = Field(description="Вид поставщика")
    holding_name: Optional[str] = Field(None, description="Наименование холдинга (если поставщик входит в холдинг)")
    previous_name: Optional[str] = Field(None, description="Предыдущее название поставщика")
    okpo: str = Field(description="ОКПО")
    nds: bool = Field(description="Плательщик НДС")
    tax_way: Optional[str] = Field(description="Система налогообложения")
    company_created_date: Optional[str] = Field(None, description="Дата создания компании")
    jur_addr: str = Field(description="Юр. адрес (адрес регистрации)")
    office_addr: str = Field(description="Фактическое местонахождение офиса")
    post_addr: str = Field(description="Почтовый адрес")
    site: Optional[str] = Field(None, description="Сайт компании")
    main_current_account: str = Field(description="Основной расчетный счет")
    correspondent_account: str = Field(description="Корреспондентский счет")
    bank: str = Field(description="Банк")
    bik: str = Field(description="БИК")
    additional_current_account: Optional[str] = Field(None, description="Дополнительный расчетный счет")
    additional_bank: Optional[str] = Field(None, description="Дополнительый Банк")
    additional_bik: Optional[str] = Field(None, description="Дополнительный БИК")
    position_manager: str = Field(description="Должность РУководителя")
    fio_manager: str = Field(description="ФИО РУководителя")
    document_manager: str = Field(description="Действует на основании")
    fio_chief_accountant: str = Field(description="ФИО Главного бухгалтера")
    position_vice_manager: Optional[str] = Field(None, description="Должность заместителя")
    fio_vice_manager: Optional[str] = Field(None, description="ФИО заместителя")
    document_vice_manager: Optional[str] = Field(None, description="Действует на основании")
    date_begin_dover: Optional[str] = Field(None, description="дата доверенности")
    employees: Optional[List[Employee]] = Field(description="Данные сотрудников")
    alco_is: bool = Field(description="Наличие алкогольной лицензии")
    alco_licensing_series: Optional[str] = Field(None, description="Серия алкогольной лицензии")
    alco_licensing_number: Optional[str] = Field(None, description="Номер алкогольной лицензии")
    alco_licensing_auth: Optional[str] = Field(None, description="Лицензионный орган")
    alco_date_range: Optional[List[str]] = Field(None, description="Период действия алкогольной лицензии")
    alco_table: Optional[List[AlcoTable]] = Field(description="подразделения, указанные в лицензии")
    wares_groups: Optional[List[WaresGroup]] = Field(description="Группы товаров")
    # contact_of_provider_table: Optional[List[ContactOfProviderTable]] = Field(
    #     description="Контактные данные для размещения заказов")
    # scheme_table: Optional[List[SchemeTable]] = Field(
    #     description="транспортная схема поставок в города присутствия магазинов")
    commercial_offer: str = Field(description="Вид коммерческого предложения * (Статус договора)")
    barcode_possibility: bool = Field(
        description="Наличие возможности печати маркировочных ярлыков с указанием штрих-кодов"
    )
    mercury_guid: Optional[str] = Field(None, description="GUID оставщика в базе Меркурий")
    stm: bool = Field(description="Возможность производства товаров под Собственной торговой маркой")
    edi: bool = Field(description="Возможность электронного обмена документами в системе EDI")
    # free_delivery: str = Field(description="Бесплатная доставка поставщика до")
    # delivery_city: str = Field(description="Указать в каком городе")
    # pallets_return: bool = Field(description="Являются ли поддоны возвратной тарой")
    # pallet: bool = Field(description="Осуществляется ли поставщиком доставка товара на поддонах? ")
    # temperature: str = Field(description="Рекомендуемый температурный режим для грузов")
    # temperature_detail: Optional[str] = Field(description="Пояснение температурный режим для грузов")
    personal_agree: bool = Field(description="СОГЛАСИЕ на обработку своих персональных данных")
    format: List[str] = Field(
        description="Формат торговой сети для поставок (Суперсторы «Самбери, супермаркеты «Самбери /Spar», "
        "дискаунтеры «Близкий», минимаркеты «Раз-Два».)"
    )
    edo: bool = Field(description="Подтверждаю возможность работы с юридически значимыми документами по ЭДО")
    # provider_edo: Optional[str] = Field(None, description="Провайдер EDI/ЭДО")
    # id_edo: Optional[str] = Field(None, description="ID в системе ЭДО")
    diadoc_counteragents: Optional[DiaDocCounteragentData] = Field(None, description="данные diadoc")
    document_manager_number: Optional[str] = Field(
        None, description="Номер действующего на основании документа руководителя организации"
    )
    date_begin: Optional[str] = Field(
        None, description="Дата действующего на основании документа руководителя организации"
    )
    document_vice_manager_number: Optional[str] = Field(
        None, description="Номер действующего на основании документа уполномоченного лица"
    )


class FormSupplierSecondStep(BaseModel):
    contact_of_provider_table: Optional[List[ContactOfProviderTable]] = Field(
        description="Контактные данные для размещения заказов"
    )
    scheme_table: Optional[List[SchemeTable]] = Field(
        description="транспортная схема поставок в города присутствия магазинов"
    )
    free_delivery: int = Field(description="Бесплатная доставка поставщика до")
    delivery_city: Optional[str] = Field(None, description="Указать в каком городе")
    pallets_return: bool = Field(description="Являются ли поддоны возвратной тарой")
    pallet: bool = Field(description="Осуществляется ли поставщиком доставка товара на поддонах? ")
    temperature: int = Field(description="Рекомендуемый температурный режим для грузов")
    temperature_detail: Optional[str] = Field(None, description="Пояснение температурный режим для грузов")

    signing_standard_form: bool = Field(
        description="Подтвердить согласие на подписание типовой формы договора поставки Покупателя"
    )


class FormSupplierThirdStep(BaseModel):
    deferment_of_payment: float = Field(description="Планируемая стартовая отсрочка платежа")
    transfer_of_ownership: str = Field(description="Переход права собственности")
    goods: float = Field(description="Штраф за недопоставку, % от суммы недопоставленного товара")
    promo: float = Field(description="Штраф за недопоставку на промо")
    service_for_orders: float = Field(description="Согласованный уровень сервиса по заказам")
    payment_premiums: float = Field(
        description="Штраф за нарушение поставщиком сроков выплаты согласованных Сторонами премий и услуг"
    )
    payment_goods: float = Field(description="Штраф за нарушение Покупателем сроков оплаты за товар")
    shipment_alco: float = Field(description="Штраф за не уведомление Покупателя об отгрузке алкогольной продукции")
    alco_warehouse: float = Field(
        description="Штраф за не уведомление или просрочку уведомления о складе алкогольной продукции"
    )
    loaded_pallet: float = Field(
        description="Штраф в случае нарушения условий поставлять товары, загруженными на поддон"
    )
    wrong_data_supplier: float = Field(description="Штраф за недостоверные данные в карточке Поставщика")
    wrong_data_goods: float = Field(description="Штраф за недостоверные данные в карточке товара")
    forgery_goods: float = Field(description="Штраф за подлог товара")
    price_fixing_period: float = Field(description="Сроки по договору поставки. Период фиксирования цен")
    period_changes_goods: float = Field(
        description="Период уведомления об изменении ассортимента поставляемой продукции"
    )
    period_termination_contract: float = Field(description="Период уведомления о расторжении договора Поставщиком")


class FormSupplierFourthStep(BaseModel):
    file_list: Optional[List[UploadFileFormSupplierHistory]] = Field(description="Список файлов прикрепленных к анкете")
    # ogrn: str = Field(description="ОГРН")


class FormSupplier(Model):
    user_login: str = Field(description="Идентификатор/логин пользователя")
    current_supplier: Optional[str] = Field(description="Поставщик")
    customer: Optional[ObjectId] = Field(default=None, description="Ссылка на справочник контрагентов (Customer)")
    status: str = Field(description="Статус анкеты FormSupplierStatuses")
    offer_id: Optional[str] = Field(default=None, description="Идентификатор анкеты Bitrix")
    created_at: datetime = Field(default_factory=datetime.now, description="Дата создания анкеты")
    updated_at: datetime = Field(default_factory=datetime.now, description="Дата последнего обновления анкеты")
    sent_at: Optional[datetime] = Field(default=None, description="Дата отправки анкеты на проверку")
    first_step: FormSupplierFirstStep = Field(description="данные первого шага")
    second_step: Optional[FormSupplierSecondStep] = None
    third_step: Optional[FormSupplierThirdStep] = None
    fourth_step: Optional[FormSupplierFourthStep] = None


class FormSupplierHistory(Model):
    form_id: str = Field(description="Ссылка на анкету")
    created_at: datetime = Field(default_factory=datetime.now, description="Дата создания")
    status: str = Field(description="Статус анкеты")
    message: Optional[str] = Field(default=None, description="Статус анкеты FormSupplierStatuses")


class CommercialTermsRule(Model):
    name: str = Field(description="Название поля на фронте")
    title: str = Field(description="Описание поля")
    min: Optional[int] = Field(default=None, description="Минимальное значение")
    max: Optional[int] = Field(default=None, description="Максимальное значение")
    initial_value: Optional[float] = Field(default=None, description="Значение по умолчанию")
    typical_condition_min: Optional[float] = Field(default=None, description="Типовое условие min")
    typical_condition_max: Optional[float] = Field(default=None, description="Типовое условие max")


class ProviderEDO(Model):
    name: str = Field(description="Название")
    code: str = Field(description="Код для корпортала")
