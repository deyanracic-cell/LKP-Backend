from typing import List, Optional

from pydantic import BaseModel, Field

from core.api.apps.price_change.schemas.enums import TypeChangeEnum


class IDBody(BaseModel):
    id: str = Field(description="Идентификатор", alias="id")


class RegionsPriceItem(BaseModel):
    id: str = Field(description="Идентификатор региона, если пустой , то общий", alias="id")
    new_price: float = Field(description="новая цена", alias="newPrice")
    comment: str = Field(description="Комментарий", alias="comment")
    last_price: Optional[float] = Field(description="последняя цена", alias="lastPrice")
    year_price: Optional[float] = Field(description="цена на начало года", alias="yearPrice")
    last_date: Optional[str] = Field(description="Дата последнего изменения", alias="lastDate")


class ChangeWaresPriceItem(BaseModel):
    id: str = Field(description="Идентификатор номенклатуры", alias="id")
    regions: List[RegionsPriceItem] = Field(description="Цены по регионам", alias="regions")


class PriceChangeApplicationAdd(BaseModel):
    # application_id: str = Field(description="Если заполнен ИД заявки, то редактирование", alias="applicationId")
    supplier_code: str = Field(description="Поставщик", alias="supplierCode")
    status: str = Field(description="Статус документа", alias="status")
    comment: str = Field(description="Комментарий", alias="comment")
    direction: str = Field(description="Формат магазинов", alias="direction")
    price_group: str = Field(description="Прайс", alias="priceGroup")
    date_from: str = Field(description="Дата применения", alias="dateFrom")
    change_wares: List[ChangeWaresPriceItem] = Field(description="Новые цены", alias="changeWares")
    type_change: Optional[TypeChangeEnum] = Field(
        default=None, description="Тип изменения цен: increase/decrease", alias="typeChange"
    )


class PriceChangeApplicationAttachmentsAdd(BaseModel):
    extension: str = Field(description="Расширение", alias="extension")
    name: str = Field(description="Название документа", alias="name")
    data: str = Field(description="Документ", alias="data")
    user_uuid: str = Field(description="Идентификатор пользователя", alias="userUuid")


class PriceChangeApplicationData(BaseModel):
    data: str = Field(description="Документ", alias="data")


class PriceChangeApplicationReApproveData(BaseModel):
    user_uuid: str = Field(description="Идентификатор пользователя", alias="userUuid")
    price_change_app_id: str = Field(description="Идентификатор заявки", alias="priceChangeAppId")


class PriceChangeApplicationSend(PriceChangeApplicationAdd):
    price_change_app_id: str = Field(description="Идентификатор заявки", alias="priceChangeAppId")


class PriceChangeApplicationSendToApproveData(PriceChangeApplicationReApproveData):
    data: List[PriceChangeApplicationSend] = Field(description="Данные заявки", alias="data")
