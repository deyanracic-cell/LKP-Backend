from typing import Optional, List
from pydantic import BaseModel, Field


class RegionsPriceItem(BaseModel):
    region_id: str = Field(description="Идентификатор региона, если пустой , то общий", alias="regionId")
    new_price: float = Field(description="новая цена", alias="newPrice")
    comment: str = Field(description="Комментарий", alias="comment")


class ChangeWaresPriceItem(BaseModel):
    id: str = Field(description="Идентификатор номенклатуры", alias="id")
    regions_price: List[RegionsPriceItem] = Field(description="Цены по регионам", alias="regionsPrice")


class PriceChangeApplicationAdd(BaseModel):
    # application_id: str = Field(description="Если заполнен ИД заявки, то редактирование", alias="applicationId")
    supplier_id: str = Field(description="Поставщик", alias="supplierId")
    status: str = Field(description="Статус документа", alias="status")
    comment: str = Field(description="Комментарий", alias="comment")
    format: str = Field(description="Формат магазинов", alias="format")
    wares_group: str = Field(description="Прайс", alias="waresGroup")
    date_from: str = Field(description="Дата применения", alias="dateFrom")
    change_wares_price: List[ChangeWaresPriceItem] = Field(description="Новые цены", alias="changeWaresPrice")


class PriceChangeApplicationAttachmentsAdd(BaseModel):
    # extension: str = Field(description="Расширение", alias="extension")
    name: str = Field(description="Название документа", alias="name")
    data: str = Field(description="Документ", alias="data")


class PriceChangeApplicationData(BaseModel):
    data: str = Field(description="Документ", alias="data")


