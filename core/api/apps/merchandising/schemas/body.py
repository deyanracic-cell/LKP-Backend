import datetime
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class MerchandiserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"


class MerchandiserBase(BaseModel):
    fio: str = Field(description="ФИО мерчендайзера")
    status: MerchandiserStatus = Field(description="Статус мерчендайзера")
    reason_for_deactivation: Optional[str] = Field(
        None, description="Причина деактивации", alias="reasonForDeactivation"
    )
    passport_series: Optional[str] = Field(None, description="Серия паспорта", alias="passportSeries")
    passport_number: Optional[str] = Field(None, description="Номер паспорта", alias="passportNumber")
    inn: Optional[str] = Field(None, description="ИНН")
    date_of_birth: Optional[datetime.date] = Field(None, description="Дата рождения", alias="dateOfBirth")
    medical_book_number: Optional[str] = Field(None, description="Номер медкнижки", alias="medicalBookNumber")
    email: Optional[str] = Field(None, description="Email")
    phone: Optional[str] = Field(None, description="Телефон")
    responsible_name: Optional[str] = Field(None, description="ФИО ответственного", alias="responsibleName")
    responsible_phone: Optional[str] = Field(None, description="Телефон ответственного", alias="responsiblePhone")
    responsible_email: Optional[str] = Field(None, description="Email ответственного", alias="responsibleEmail")
    stores: List[str] = Field([], description="Список магазинов")
    foto: Optional[str] = Field(None, description="Фото в base64")


class MerchandiserCreate(MerchandiserBase):
    pass


class MerchandiserUpdate(MerchandiserBase):
    pass


class MerchandiserResponse(MerchandiserBase):
    guid: UUID = Field(description="Уникальный идентификатор мерчендайзера")
    created_at: datetime.datetime = Field(description="Дата создания", alias="createdAt")
    updated_at: datetime.datetime = Field(description="Дата обновления", alias="updatedAt")


class MerchandiserShortResponse(BaseModel):
    fio: str = Field(description="ФИО мерчендайзера")
    status: MerchandiserStatus = Field(description="Статус мерчендайзера")
    reason_for_deactivation: Optional[str] = Field(
        None, description="Причина деактивации", alias="reasonForDeactivation"
    )


class MerchandiserListResponse(BaseModel):
    data: List[MerchandiserShortResponse] = Field(description="Список мерчендайзеров")
    total: int = Field(description="Общее количество мерчендайзеров")


class MerchandiserFilter(BaseModel):
    id: str = Field(description="Имя поля для фильтрации")
    value: str = Field(description="Значение фильтра")


class MerchandiserSort(BaseModel):
    id: str = Field(description="Имя поля для сортировки")
    asc: bool = Field(description="Направление сортировки (true - по возрастанию)")


class MerchandiserListParams(BaseModel):
    start: int = Field(0, description="Смещение для пагинации")
    size: int = Field(20, description="Количество записей на странице")
    filter: List[MerchandiserFilter] = Field([], description="Фильтры")
    sort: List[MerchandiserSort] = Field([], description="Сортировка")


class MerchandiserFotoResponse(BaseModel):
    foto: str = Field(description="Фото в base64")
    content_type: str = Field(description="Тип содержимого", alias="contentType")
