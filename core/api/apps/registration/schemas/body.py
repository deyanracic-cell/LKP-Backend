from typing import List, Optional

from pydantic import BaseModel, Field


class RegistrationPartnerBody(BaseModel):
    type: str = Field(description="Тип партнера")
    contract: bool = Field(description="есть действующий договор поставки?")
    inn: str = Field(description="ИНН компании")
    name: str = Field(description="Название компании")
    address: str = Field(description="Адрес компании")
    job: str = Field(description="Должность пользователя")
    lastname: str = Field(description="Фамилия пользователя")
    firstname: str = Field(description="Имя пользователя")
    surname: str = Field(description="Отчество пользователя", default=None)
    phone: str = Field(description="Телефон пользователя")
    email: str = Field(description="Почта")
    password: str = Field(description="Пароль")
    wares_group: Optional[List[str]] = Field(None, description="Группы товаров поставщика", alias="waresGroup")
    services: Optional[List[str]] = Field(None, description="Планирую работать в следующих сервисах ЛКП")
    hashed_password: Optional[str] = Field(description="Хэш пароля", alias="hashedPassword", default=None)
    company_type: Optional[str] = Field(None, description="Тип компании", alias="companyType")
