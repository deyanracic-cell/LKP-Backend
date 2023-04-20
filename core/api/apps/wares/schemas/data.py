from pydantic import Field

from core.base.schemas.odm.core import BaseModelSchemaODM


class Value(BaseModelSchemaODM):
    id: str
    value: str


class Status(Value):
    orderNumber: int


class ApplicationsData(BaseModelSchemaODM):
    id: str = Field(description="УИД заявки")
    name: str = Field(description="Название")
    number: str = Field(description="Номер")
    date: str = Field(description="Дата применения цены")
    status: Status = Field(description="Статус")
    supplier: Value = Field(description="Поставщик")
    author: Value = Field(description="Автор")
