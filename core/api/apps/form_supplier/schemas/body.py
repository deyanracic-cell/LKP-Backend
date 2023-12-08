from typing import Optional, List, Union

from fastapi import File, UploadFile, Form
from odmantic import ObjectId
from pydantic import BaseModel, Field

from core.api.apps.form_supplier.schemas.data import FileUploadData, FormStatusCorportal
from core.base.schemas.core import BaseModelSchema
from core.base.schemas.odm.core import BaseModelSchemaODM


class FormSupplierFileAdd(BaseModel):
    file: UploadFile = File(...)
    user_id: str = Form(..., alias='userId'),
    code_file: str = Form(..., alias='codeFile'),
    form_id: str = Form(..., alias='formId'),
    supplier_id: Optional[str] = Form(..., alias='supplierId'),


class AlcoTable(BaseModelSchemaODM):
    adr: str = Field(description="Адрес")
    kpp: str = Field(description="КПП ОП")
    square: str = Field(description="Площадь")


class WaresGroup(BaseModelSchemaODM):
    wares_food: str = Field(description="Направление", alias='waresFood')
    group_type: str = Field(description="Группа", alias='groupType')
    segment_type: str = Field(description="Сегменты", alias='segmentType')
    brands: Optional[str] = Field(description="Торговые марки")
    status: str = Field(description="Статус в отношении категории или ТМ")


class SchemeTable(BaseModelSchemaODM):
    where: str = Field(description="Куда")
    way: str = Field(description="Способ отправки грузов")
    cond: str = Field(description="Условия отправки грузов")
    min: Optional[str] = Field(description="Мин. партия отгрузки: в руб./или в транс.ед.")
    percent: Optional[str] = Field(description="% трансп. затрат от суммы отгрузки")
    days: str = Field(description="Срок транспортировки груза, дней")


class ContactOfProviderTable(BaseModelSchemaODM):
    producer: str = Field(description="Производитель")
    segment: str = Field(description="Сегменты")
    city: str = Field(description="Города")
    fio: str = Field(description="ФИО, должность")
    email: str = Field(description="Эл.адрес")
    phone: str = Field(description="Телефон")
    time_range: Optional[List[str]] = Field(description="", alias='timeRange')


class Employee(BaseModelSchemaODM):
    code: str = Field(description="Код корпортала")
    post: Optional[str] = Field(description="Роль")
    job: Optional[str] = Field(description="Должность")
    fio: Optional[str] = Field(description="Фио")
    phone: Optional[str] = Field(description="Телефон")
    email: Optional[str] = Field(description="Эл.почта")


class FormSupplierFirstStep(BaseModelSchemaODM):
    ogrn: str = Field(description="ОГРН")
    kpp: str = Field(description="КПП")
    inn: str = Field(description="ИНН")
    full_name: str = Field(description="Полное наименование", alias='fullName')
    short_name: str = Field(description="Сокращенное наименование", alias='shortName')
    type: str = Field(description="Вид поставщика")
    holding_name: str = Field(description="Наименование холдинга (если поставщик входит в холдинг)",
                              alias='holdingName')
    previous_name: str = Field(description="Предыдущее название поставщика", alias='previousName')
    okpo: str = Field(description="ОКПО")
    nds: bool = Field(description="Плательщик НДС")
    tax_way: Optional[str] = Field(description="Система налогообложения", alias='taxWay')
    company_created_date: Optional[str] = Field(description="Дата создания компании", alias='companyCreatedDate')
    jur_addr: str = Field(description="Юр. адрес (адрес регистрации)", alias='jurAddr')
    office_addr: str = Field(description="Фактическое местонахождение офиса", alias='officeAddr')
    post_addr: str = Field(description="Почтовый адрес", alias='postAddr')
    site: str = Field(description="Сайт компании")
    main_current_account: str = Field(description="Основной расчетный счет", alias='mainCurrentAccount')
    correspondent_account: str = Field(description="Корреспондентский счет", alias='correspondentAccount')
    bank: str = Field(description="Банк")
    bik: str = Field(description="БИК")
    additional_current_account: str = Field(description="Дополнительный расчетный счет",
                                            alias='additionalCurrentAccount')
    additional_bank: str = Field(description="Дополнительый Банк", alias='additionalBank')
    additional_bik: str = Field(description="Дополнительный БИК", alias='additionalBik')
    position_manager: str = Field(description="Должность РУководителя", alias='positionManager')
    fio_manager: str = Field(description="ФИО РУководителя", alias='fioManager')
    document_manager: str = Field(description="Действует на основании", alias='documentManager')
    fio_chief_accountant: str = Field(description="ФИО Главного бухгалтера", alias='fioChiefAccountant')
    position_vice_manager: Optional[str] = Field(description="Должность заместителя", alias='positionViceManager')
    fio_vice_manager: Optional[str] = Field(description="ФИО заместителя", alias='fioViceManager')
    document_vice_manager: Optional[str] = Field(description="Действует на основании", alias='documentViceManager')
    date_begin_dover: Optional[str] = Field(description="дата доверенности", alias='dateBeginDover')
    employees: Optional[List[Employee]] = Field(description="Данные сотрудников")
    alco_is: bool = Field(description="Наличие алкогольной лицензии", alias='alcoIs')
    alco_licensing_series: str = Field(description="Серия алкогольной лицензии", alias='alcoLicensingSeries')
    alco_licensing_number: str = Field(description="Номер алкогольной лицензии", alias='alcoLicensingNumber')
    alco_licensing_auth: str = Field(description="Лицензионный орган", alias='alcoLicensingAuth')
    alco_date_range: List[str] = Field(description="Период действия алкогольной лицензии", alias='alcoDateRange')
    alco_table: Optional[List[AlcoTable]] = Field(description="подразделения, указанные в лицензии", alias='alcoTable')
    wares_groups: Optional[List[WaresGroup]] = Field(description="Группы товаров", alias='waresGroups')
    contact_of_provider_table: Optional[List[ContactOfProviderTable]] = Field(
        description="Контактные данные для размещения заказов", alias='contactOfProviderTable')
    scheme_table: Optional[List[SchemeTable]] = Field(
        description="транспортная схема поставок в города присутствия магазинов", alias='schemeTable')
    commercial_offer: str = Field(description="Вид коммерческого предложения * (Статус договора)",
                                  alias='commercialOffer')
    barcode_possibility: bool = Field(
        description="Наличие возможности печати маркировочных ярлыков с указанием штрих-кодов",
        alias='barcodePossibility')
    mercury_guid: Optional[str] = Field(description="GUID оставщика в базе Меркурий", alias='mercuryGuid')
    stm: bool = Field(description="Возможность производства товаров под Собственной торговой маркой")
    edi: bool = Field(description="Возможность электронного обмена документами в системе EDI")
    free_delivery: str = Field(description="Бесплатная доставка поставщика до", alias='freeDelivery')
    delivery_city: str = Field(description="Указать в каком городе", alias='deliveryCity')
    pallets_return: bool = Field(description="Являются ли поддоны возвратной тарой", alias='palletsReturn')
    pallet: bool = Field(description="Осуществляется ли поставщиком доставка товара на поддонах? ")
    temperature: str = Field(description="Рекомендуемый температурный режим для грузов")
    temperature_detail: Optional[str] = Field(description="Укажите режим хранения и для каких видов товаров",
                                              alias='temperatureDetail')
    personal_agree: bool = Field(description="СОГЛАСИЕ на обработку своих персональных данных", alias='personalAgree')


class FormSupplierSecondStep(BaseModelSchemaODM):
    file_list: Optional[List[FileUploadData]] = Field(description="Список файлов прикрепленных к анкете",
                                                      alias='fileList')


class FormSupplierBody(BaseModelSchemaODM):
    # пробовала наследовать от FormSupplier, но ошибка при преобразовании
    id: Optional[Union[str, ObjectId]] = Field(description="Идентификатор анкеты", alias='formId')
    user_login: str = Field(description="Идентификатор/логин пользователя", alias='userLogin')
    current_supplier: Optional[str] = Field(description="Поставщик", alias='currentSupplier')
    status: str = Field(description="Статус анкеты")
    first_step: Optional[FormSupplierFirstStep] = Field(description="данные первого шага", alias='firstStep')
    second_step: Optional[FormSupplierSecondStep] = Field(default=None, description="данные второго шага",
                                                          alias='secondStep')


class FormSupplierActiveData(BaseModelSchema):
    corportal_data: Optional[FormStatusCorportal] = Field(title='данные по статусам с корпортала',
                                                          alias='corportalData')
    form_data: Optional[FormSupplierBody] = Field(title='сохраненная анкета', alias='formData')
