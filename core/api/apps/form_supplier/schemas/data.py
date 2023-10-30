import enum
from typing import Optional
from pydantic import Field

from core.base.schemas.core import BaseModelSchema
from core.base.schemas.odm.core import BaseModelSchemaODM


class ManagementItem(BaseModelSchemaODM):
    name: Optional[str] = Field(description="ФИО руководителя")
    post: Optional[str] = Field(description="Должность")


class Address(BaseModelSchemaODM):
    value: Optional[str] = Field(description="Адрес юридический")


class Name(BaseModelSchemaODM):
    fullWithOpf: Optional[str] = Field(description="Полное наименование", alias='full_with_opf')
    shortWithOpf: Optional[str] = Field(description="Сокращенное наименование", alias='short_with_opf')


class Status(enum.Enum):
    ACTIVE = 'ACTIVE'
    LIQUIDATING = 'LIQUIDATING'
    LIQUIDATED = 'LIQUIDATED'
    BANKRUPT = 'BANKRUPT'
    REORGANIZING = 'REORGANIZING'


class State(BaseModelSchemaODM):
    status: Optional[Status] = Field(description="статус организации")


class Type(enum.Enum):
    LEGAL = 'LEGAL'
    INDIVIDUAL = 'INDIVIDUAL'


class SupplierByName(BaseModelSchema):
    """No description"""
    name: Optional[Name] = Field(description="")
    inn: Optional[str] = Field(description="ИНН ")
    kpp: Optional[str] = Field(description="КПП")
    ogrn: Optional[str] = Field(description="ОГРН ")
    okpo: Optional[str] = Field(description="Код ОКПО ")
    type: Type = Field(description="ОГРН ")
    management: Optional[ManagementItem] = Field(description="")
    address: Optional[Address] = Field(description="")
    state: Optional[State] = Field(description="")


class SupplierByNameData(BaseModelSchema):
    data: SupplierByName = Field(description=" ")