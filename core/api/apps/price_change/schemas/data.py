from typing import List, Optional, Union

from pydantic import Field

from core.api.apps.price_change.schemas.enums import TypeChangeEnum
from core.base.schemas.odm.core import BaseModelSchemaODM


class Value(BaseModelSchemaODM):
    id: str
    value: str


class WaresGroupsData(BaseModelSchemaODM):
    id: str = Field(description="УИД сегмента")
    name: str = Field(description="Название")
    date: str = Field(description="Дата последней пеереоценки")
    active: bool = Field(description="Активность прайслиста")


class ApplicationsData(BaseModelSchemaODM):
    id: str = Field(description="УИД заявки")
    name: str = Field(description="Название")
    number: str = Field(description="Номер")
    date: str = Field(description="Дата применения цены")
    status: Value = Field(description="Статус")
    error: bool = Field(default=False, description="Есть ли ошибки ")
    type_change: Optional[TypeChangeEnum] = Field(
        None, description="Тип изменения цен: increase/decrease", alias="typeChange"
    )


class PriceWaresData(BaseModelSchemaODM):
    last_price: Optional[float] = Field(None, Nonedescription="Цена текущая", alias="lastPrice")
    last_date: Optional[str] = Field(None, description="Дата последнего изменений", alias="lastDate")
    new_price: Optional[float] = Field(None, description="Новая цена", alias="newPrice")
    year_price: Optional[float] = Field(None, description="Цена на начало года", alias="yearPrice")
    comment: Optional[str] = Field("", description="Комментарий")


class ApprovalData(BaseModelSchemaODM):
    position: str = Field(description="Должность", alias="position")
    comment: str = Field(description="Комментарий", alias="comment")
    approval: bool = Field(False, description="Согласование", alias="approval")


class RegionPriceWaresData(PriceWaresData):
    id: Optional[str] = Field("", description="Регион id. если общие - пустой", alias="id")
    value: str = Field(description="Регион", alias="value")
    approval: Optional[List[ApprovalData]] = Field(False, description="Согласователи. если есть", alias="approval")


class WaresGroupListWaresData(BaseModelSchemaODM):
    id: str = Field(description="УИД")
    activity: bool = Field(description="Активность")
    name: str = Field(description="Название")
    code: int = Field(description="Код товара")
    producer: str = Field(description="Производитель")
    # common_price: PriceWaresData = Field(description="Общая цена", alias="commonPrice")
    regions_price: List[RegionPriceWaresData] = Field(description="Цены", alias="regionsPrice")


class IdData(BaseModelSchemaODM):
    id: Union[List[str], str] = Field(description="Идентификатор заявки", alias="id")


class ApplicationWaresListData(WaresGroupListWaresData):
    changed: bool = Field(description="Было ли изменение цены в текущей заявке", alias="changed")
    warning: bool = Field(default=False, description="Нарушение условий по изменению цены")
    warning_description: Optional[str] = Field("", description="Текст предупреждения", alias="warningDescription")


class ApplicationGetData(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор", alias="id")
    number: str = Field(description="Номер", alias="number")
    name: str = Field(description="Наименование", alias="name")
    status: Value = Field(description="Статус заявки", alias="status")
    comment: str = Field(description="Комментарий", alias="comment")
    direction: Optional[Value] = Field(description="Формат магазинов", alias="direction")
    price_list: Value = Field(description="Прайс", alias="priceList")
    date_from: str = Field(description="Дата применения", alias="dateFrom")
    wares_list: List[ApplicationWaresListData] = Field(description="Список номенклатуры с ценами", alias="waresList")
    base: Optional[Value] = Field(None, description="Документ основание", alias="base")
    type_change: Optional[TypeChangeEnum] = Field(
        None, description="Тип изменения цен: increase/decrease", alias="typeChange"
    )


class WaresHistoryData(BaseModelSchemaODM):
    id: Union[str, int] = Field(description="Идентификатор", alias="id")
    period: str = Field(description="Дата", alias="period")
    waresgroup_name: str = Field(description="Товарная группа", alias="waresgroupName")
    wares: str = Field(description="Номенклатура", alias="wares")
    region: str = Field(description="Регион", alias="region")
    price: float = Field(description="Цена", alias="price")
    percent: Optional[float] = Field(description="Процент изменения цены", alias="percent")


class ApplicationAttachmentsListData(BaseModelSchemaODM):
    id: str = Field(description="Идентификатор", alias="id")
    name: str = Field(description="Наименование", alias="name")
    date: str = Field(description="Дата", alias="date")
    author: str = Field(description="Автор", alias="author")


class WaresRulesData(BaseModelSchemaODM):
    inflation: float = Field(description="Инфляция")
    day: int = Field(description="Кол-во дней с последнего изменения цен")


class ApplicationsStatisticsData(BaseModelSchemaODM):
    creating: Optional[int] = Field(description="Кол-во созданных заявок")
    to_be_agreed: Optional[int] = Field(description="Кол-во заявок, требующих согласование", alias="toBeAgreed")
    to_be_agreed_supplier: Optional[int] = Field(
        description="Кол-во заявок, требующих согласование поставщика", alias="toBeAgreedSupplier"
    )
    to_be_agreed_manager: Optional[int] = Field(
        description="Кол-во заявок, требующих согласование менеджера", alias="toBeAgreedManager"
    )
    overdue: Optional[int] = Field(description="Кол-во просроченных заявок")
