from datetime import date, datetime
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class MerchandiserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"


class MerchandiserShortData(BaseModel):
    """Краткие данные о мерчендайзере для списка"""

    guid: UUID = Field(description="Уникальный идентификатор мерчендайзера")
    fio: str = Field(description="ФИО мерчендайзера")
    status: MerchandiserStatus = Field(description="Статус мерчендайзера")
    reason_for_deactivation: Optional[str] = Field(
        None, description="Причина деактивации", alias="reasonForDeactivation"
    )


class MerchandiserData(BaseModel):
    """Полные данные о мерчендайзере"""

    guid: UUID = Field(description="Уникальный идентификатор мерчендайзера")
    fio: str = Field(description="ФИО мерчендайзера")
    status: MerchandiserStatus = Field(description="Статус мерчендайзера")
    reason_for_deactivation: Optional[str] = Field(
        None, description="Причина деактивации", alias="reasonForDeactivation"
    )
    passport_series: Optional[str] = Field(None, description="Серия паспорта", alias="passportSeries")
    passport_number: Optional[str] = Field(None, description="Номер паспорта", alias="passportNumber")
    inn: Optional[str] = Field(None, description="ИНН")
    date_of_birth: Optional[date] = Field(None, description="Дата рождения", alias="dateOfBirth")
    medical_book_number: Optional[str] = Field(None, description="Номер медкнижки", alias="medicalBookNumber")
    email: Optional[str] = Field(None, description="Email")
    phone: Optional[str] = Field(None, description="Телефон")
    responsible_name: Optional[str] = Field(None, description="ФИО ответственного", alias="responsibleName")
    responsible_phone: Optional[str] = Field(None, description="Телефон ответственного", alias="responsiblePhone")
    responsible_email: Optional[str] = Field(None, description="Email ответственного", alias="responsibleEmail")
    stores: List[str] = Field([], description="Список магазинов")
    created_at: datetime = Field(description="Дата создания", alias="createdAt")
    updated_at: datetime = Field(description="Дата обновления", alias="updatedAt")


class MerchandiserStatusData(BaseModel):
    """Данные о статусе мерчендайзера"""

    guid: UUID = Field(description="Уникальный идентификатор мерчендайзера")
    status: MerchandiserStatus = Field(description="Статус мерчендайзера")
    reason_for_deactivation: Optional[str] = Field(
        None, description="Причина деактивации", alias="reasonForDeactivation"
    )


class MerchandiserFotoData(BaseModel):
    """Данные о фото мерчендайзера"""

    guid: UUID = Field(description="Уникальный идентификатор мерчендайзера")
    foto: str = Field(description="Фото в формате base64")
    content_type: str = Field(description="Тип содержимого", alias="contentType")
