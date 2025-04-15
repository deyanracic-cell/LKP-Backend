import enum
from typing import List, Optional

from odmantic import ObjectId
from pydantic import Field

from core.api.apps.comm.schemas.data import Value

# from core.api.apps.form_supplier.schemas.body import FormSupplierBody
from core.base.schemas.core import BaseModelSchema
from core.base.schemas.odm.core import BaseModelSchemaODM


class ManagementItem(BaseModelSchemaODM):
    name: Optional[str] = Field(description="ФИО руководителя")
    post: Optional[str] = Field(description="Должность")


class Address(BaseModelSchemaODM):
    value: Optional[str] = Field(description="Адрес юридический")


class Name(BaseModelSchemaODM):
    fullWithOpf: Optional[str] = Field(description="Полное наименование", alias="full_with_opf")
    shortWithOpf: Optional[str] = Field(description="Сокращенное наименование", alias="short_with_opf")


class Status(enum.Enum):
    ACTIVE = "ACTIVE"
    LIQUIDATING = "LIQUIDATING"
    LIQUIDATED = "LIQUIDATED"
    BANKRUPT = "BANKRUPT"
    REORGANIZING = "REORGANIZING"


class State(BaseModelSchemaODM):
    status: Optional[Status] = Field(description="статус организации")


class Type(enum.Enum):
    LEGAL = "LEGAL"
    INDIVIDUAL = "INDIVIDUAL"


class SupplierByName(BaseModelSchema):
    """No description"""

    name: Optional[Name] = Field(description="")
    inn: Optional[str] = Field(description="ИНН ")
    kpp: Optional[str] = Field(None, description="КПП")
    ogrn: Optional[str] = Field(description="ОГРН ")
    okpo: Optional[str] = Field(description="Код ОКПО ")
    type: Type = Field(description="ОГРН ")
    management: Optional[ManagementItem] = Field(None, description="")
    address: Optional[Address] = Field(description="")
    state: Optional[State] = Field(description="")


class SupplierByNameData(BaseModelSchema):
    data: SupplierByName = Field(description=" ")


class ValueLabelData(BaseModelSchema):
    value: str | int = Field(title="Значение для отправки в битрикс")
    label: str = Field(title="Описание поля для выпадающего списка")
    typical_condition: bool = Field(default=True, title="Типовое условие", alias="typicalCondition")


class CityData(BaseModelSchema):
    id: str = Field(title="Идентификатор")
    value: str = Field(title="Наименование")
    presence: bool = Field(title="Присутствие сети в городе")
    region: Value = Field(title="Регион")


class OrganizationTypeData(ValueLabelData):
    code: str = Field(title="Код типа организации в соотвествии с DADATA")


class FreeDeliveryData(ValueLabelData):
    need_city: bool = Field(title="При выборе пункта выводить поле выбора города", alias="needCity")


class TempModeData(ValueLabelData):
    need_detail: bool = Field(title="При выборе пункта выводить поле с описанием", alias="needDetail")


class TaxSystemData(ValueLabelData):
    payer_VAT: Optional[bool] = Field(title="плательщик НДС", alias="payerVAT")


class ContactData(Value):
    required: bool = Field(title="обязательное поле")


class FileData(BaseModelSchema):
    code: str = Field(title="Код для отправки в битрикс")
    title: str = Field(title="заголовок")
    title_template: Optional[str] = Field(title="заголовок шаблона для скачивания", alias="titleTemplate")
    link_template: Optional[str] = Field(title="ссылка шаблона для скачивания", alias="linkTemplate")
    required: Optional[bool] = Field(title="обязательно ли для заполнения")

    class Config:
        from_attributes = True


class FileUploadData(BaseModelSchema):
    id: ObjectId = Field(title="Идентификатор коллекции UploadFileFormSupplierHistory")
    path_abs: str = Field(title="Ссылка на сохраненый документ", alias="pathAbs")
    path_real: str = Field(title="Ссылка на сохраненый документ", alias="pathReal")
    path_user: str = Field(title="Подменная Ссылка с пользовательским названием", alias="pathUser")
    code_file: str = Field(title="", alias="codeFile")
    file_user_name: str = Field(title="", alias="fileUserName")
    hash: str = Field(title="", alias="hash")


class FormStatusCorportal(BaseModelSchema):
    status_code: str = Field(title="номер статуса", alias="statusCode")
    status: str = Field(title="текс статуса")
    editable: bool = Field(title="возможность редактирования анкеты в текущем статусе")
    error_details: dict = Field(title="сообщения об ошибках", alias="errorDetails")


class CommercialTermsRuleData(BaseModelSchema):
    name: str = Field(description="Название поля на фронте")
    title: str = Field(description="Описание поля")
    min: Optional[int] = Field(description="Минимальное значение")
    max: Optional[int] = Field(description="Максимальное значение")
    initial_value: Optional[float] = Field(description="Значение по умолчанию", alias="initialValue")
    typical_condition_min: Optional[float] = Field(description="Типовое условие min", alias="typicalConditionMin")
    typical_condition_max: Optional[float] = Field(description="Типовое условие max", alias="typicalConditionMax")

    class Config:
        from_attributes = True


class ProviderEDOData(BaseModelSchema):
    name: str = Field(description="Название")
    code: str = Field(description="Код для корпортала")

    class Config:
        from_attributes = True


class StandardFormContractData(BaseModelSchema):
    title: str = Field(description="Название")
    link: str = Field(description="Ссылка на файл")
    segments: Optional[List[str]] = Field(description="Коды сегментов")

    class Config:
        from_attributes = True


class DiaDocCounteragentData(BaseModelSchema):
    box_id: str = Field(description="Идентификатор ящика организации")
    title: str = Field(description="Название организации")
    fns_participant_id: str = Field(description="Идентификатор организации-участника документооборота")
    status: str = Field(description="Статус")
    error: bool = Field(description="Признак ошибки")
    message: Optional[str] = Field(None, description="Сообщение об ошибке")


class TransportCity(BaseModelSchema):
    id: str = Field(description="Идентификатор города")
    value: str = Field(description="Наименование")
    is_rc: bool = Field(description="Признак РЦ")
