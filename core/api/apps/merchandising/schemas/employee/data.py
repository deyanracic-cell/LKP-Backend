from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class MerchandiserShortData(BaseModel):
    """Краткие данные о мерчендайзере для списка"""

    guid: UUID = Field(description="Уникальный идентификатор мерчендайзера")
    fio: str = Field(description="ФИО мерчендайзера")
    status: str = Field(description="Статус мерчендайзера")
    is_active: bool = Field(alias="isActive")
    not_all_required_fields_are_filled_in: bool = Field(alias="notAllRequiredFieldsAreFilledIn")
    reason_for_deactivation: Optional[str] = Field(
        None, description="Причина деактивации", alias="reasonForDeactivation"
    )
    comment_for_deactivation: Optional[str] = Field(
        "", description="Комментарий деактивации", alias="commentForDeactivation"
    )
    comment_for_activation: Optional[str] = Field(
        "", description="Комментарий активации", alias="commentForActivation"
    )


class MerchandiserData(BaseModel):
    """Полные данные о мерчендайзере"""

    guid: UUID = Field(description="Уникальный идентификатор мерчендайзера")
    fio: str = Field(description="ФИО мерчендайзера")
    status: str = Field(description="Статус мерчендайзера")
    reason_for_deactivation: Optional[str] = Field(
        None, description="Причина деактивации", alias="reasonForDeactivation"
    )
    passport_series: Optional[str] = Field(None, description="Серия паспорта", alias="passportSeries")
    passport_number: Optional[str] = Field(None, description="Номер паспорта", alias="passportNumber")
    inn: Optional[str] = Field(None, description="ИНН")
    date_of_birth: Optional[str] = Field(None, description="Дата рождения", alias="dateOfBirth")
    medical_book_number: Optional[str] = Field(None, description="Номер медкнижки", alias="medicalBookNumber")
    email: Optional[str] = Field(None, description="Email")
    phone: Optional[str] = Field(None, description="Телефон")
    responsible_name: Optional[str] = Field(None, description="ФИО ответственного", alias="responsibleName")
    responsible_phone: Optional[str] = Field(None, description="Телефон ответственного", alias="responsiblePhone")
    responsible_email: Optional[str] = Field(None, description="Email ответственного", alias="responsibleEmail")
    stores: List[str] = Field([], description="Список магазинов")
    residential_address: Optional[str] = Field(None, description="Адрес проживания", alias="residentialAddress")


class MerchandiserStatusData(BaseModel):
    """Данные о статусе мерчендайзера"""

    guid: UUID = Field(description="Уникальный идентификатор мерчендайзера")
    status: str = Field(description="Статус мерчендайзера")
    reason_for_deactivation: Optional[str] = Field(
        None, description="Причина деактивации", alias="reasonForDeactivation"
    )


class MerchandiserPhotoData(BaseModel):
    """Данные о фото мерчендайзера"""

    photo: Optional[str] = Field(description="Фото в формате base64")
