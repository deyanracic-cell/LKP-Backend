import datetime
from typing import List, Optional
from pydantic import Field
from core.base.schemas.odm.core import BaseModelSchemaODM


class Value(BaseModelSchemaODM):
    id: str
    value: str


class WaresGroupsData(BaseModelSchemaODM):
    id: str = Field(description="УИД сегмента")
    name: str = Field(description="Название")
    date: str = Field(description="Дата последней пеереоценки")


class ApplicationsData(BaseModelSchemaODM):
    id: str = Field(description="УИД заявки")
    name: str = Field(description="Название")
    number: str = Field(description="Номер")
    date: str = Field(description="Дата применения цены")
    status: Value = Field(description="Статус")

