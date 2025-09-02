from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class MerchandiserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"


class MerchandiserBase(BaseModel):
    fio: Optional[str] = Field(None, description="ФИО мерчендайзера")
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
    stores: Optional[List[str]] = Field(None, description="Список магазинов")
    photo: Optional[str] = Field(None, description="Фото в base64")
    photo_name: Optional[str] = Field(None, alias="photoName")
    residential_address: Optional[str] = Field(None, description="Адрес проживания", alias="residentialAddress")


class MerchandiserCreate(MerchandiserBase):
    supplier_id: Optional[str] = Field(None, description="Код контрагента", alias="supplierId")


class MerchandiserUpdate(MerchandiserBase):
    status: Optional[str] = Field(None, description="Статус мерчендайзера")
    reason_for_deactivation: Optional[str] = Field(
        None, description="Причина деактивации", alias="reasonForDeactivation"
    )
    comment_for_deactivation: Optional[str] = Field(
        "", description="Комментарий деактивации", alias="commentForDeactivation"
    )
    comment_for_activation: Optional[str] = Field(
        "", description="Комментарий активации", alias="commentForActivation"
    )
    delete_mark: Optional[bool] = Field(False, description="Флаг удаления", alias="deleteMark")
    supplier_id: Optional[str] = Field(None, description="Код контрагента", alias="supplierId")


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


class MerchandiserPhotoResponse(BaseModel):
    photo: str = Field(description="Фото в base64")
