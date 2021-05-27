from typing import Any, List, Optional, Union
from odmantic import Model, ObjectId, Field
from ..srv.security.security import get_password_hash, verify_password
from email_validator import ValidatedEmail


class Permission(Model):
    endpoint: str
    method: str


class Role(Model):
    name: str
    disabled: Optional[bool] = False
    access: List[ObjectId]


class User(Model):
    """
    Модель юзеров
    """
    login: str = Field(primary_field=True)
    disabled: Optional[bool] = False
    hashed_password: Optional[str] = None
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    roles: Optional[List[ObjectId]]
    UUID: Optional[str] = None

    # pattern = '^(?!\.)(([^""\r\\]|\\[""\r\\])*""|' \
    #           + '([-a-z0-9!#$%&*+/=?^_`{|}~]|(?<!\.)\.)*)(?<!\.)' \
    #           + '@[a-z0-9][\w\.-]*[a-z0-9]\.[a-z][a-z\.]*[a-z]$'

    email: Optional[str] = Field(regex='[A-Za-z0-9]')

    services: Union[list, dict, None] = None  # Список сервисов из 1с
    suppliers: Optional[list] = None  # Список поставщиков из 1с
    current_supplier: Optional[dict] = None  # Текущий поставщик из 1с
    name: Optional[str] = None
    company: Optional[str] = None

    def check_password(self, password: str):
        return verify_password(password, self.hashed_password)


class UserInLogin(Model):
    password: str
    login: str

    def add(self):
        self.password


class Post(Model):
    test: Any
    comment: Any
